# Framework seams — backwards-compatible auth paths

Code reading only. No requests were sent to Shopify, to a dev store, or to any other host.

Sources, pinned:

- `Shopify/shopify_app` **v23.0.3** (`e44a2919a185a7f457f1dd6e46f83f8d9c295e9d`)
- `Shopify/shopify-api-ruby` **v16.4.0** (`bf75c566c9bd961550ec78a96264b13e12d8afaf`)

Line numbers below are those tags. Paths are inside each repo.

Each seam is walked from the deepest checker and the bytes it actually signs, back out to the controller that still routes it. The question in every case is the same: a legacy dialect is still compiled in, and it does not decide the same way as the path that replaced it.

Live checks, when Muse runs them, stay on our own dev apps and our own dev stores. Where a check would post a credential, the note says to aim it at a local listener in a unit test, not at Shopify.

---

## 1. Webhook HMAC

### Deepest checker

`shopify-api-ruby` `lib/shopify_api/utils/hmac_validator.rb` lines 13–39.

`HmacValidator.validate` HMACs `verifiable_query.to_signable_string` with SHA-256 and hex-compares it to `verifiable_query.hmac`. It tries `Context.api_secret_key` first. If that fails and `Context.old_api_secret_key` is neither `nil` nor `""`, it tries the old key. A whitespace-only old key is tried. There is no expiry on the fallback.

For a webhook, the signed string is the raw body and nothing else.

`shopify-api-ruby` `lib/shopify_api/webhooks/request.rb` lines 11–13 and 35–38:

- `to_signable_string` returns `@raw_body`.
- `hmac` is `Digest.hexencode(Base64.decode64(header))`. `Base64.decode64` is the lenient decoder: it ignores newlines and characters outside the alphabet.

Topic, shop, webhook id, and API version are not in that string.

`shopify-api-ruby` `lib/shopify_api/webhooks/registry.rb` lines 188–200 calls `HmacValidator.validate` and then dispatches on `request.topic` and passes `request.shop` into the handler. Those two values come from headers.

### Header dialect inside the same object

`shopify-api-ruby` `lib/shopify_api/webhooks/request.rb` lines 45–69.

Header names are lowercased, a leading `http_` is stripped, and `_` becomes `-`. Lookup is:

```ruby
@headers["shopify-#{name}"] || @headers["x-shopify-#{name}"]
```

The unprefixed `shopify-*` name wins whenever it is present. The `x-shopify-*` name is the fallback. v16.2.0 added the unprefixed names (`CHANGELOG.md` in that repo, "Support new `shopify-*` webhook header format"). The test that sends both names uses the same value on each (`test/webhooks/request_test.rb`, `test_create_webhook_request_with_both_header_formats`). It does not cover the case where the two names differ.

Required headers are only topic, hmac, and shop domain (lines 51–54). `webhook-id` and `api-version` are optional. A missing one becomes `nil` at the handler. `T.cast` does not check that at runtime.

### Surface verifier, different protocol

`shopify_app` `lib/shopify_app/controller_concerns/payload_verification.rb` lines 9–22, used by `lib/shopify_app/controller_concerns/webhook_verification.rb` lines 15–20 and by `app/controllers/shopify_app/extension_verification_controller.rb` lines 11–15.

This checker:

- reads only `HTTP_X_SHOPIFY_HMAC_SHA256` (the legacy `X-Shopify-Hmac-Sha256` header);
- compares that header, as a string, to `Base64.strict_encode64` of the raw HMAC bytes;
- tries `ShopifyApp.configuration.secret` and `ShopifyApp.configuration.old_secret`, after `.reject(&:blank?)`.

`blank?` drops `nil`, `""`, and whitespace. The API library’s HMAC fallback skips only `nil` and `""`, so a whitespace-only old key is still tried. The JWT fallback (seam 4) tries any truthy value, and `""` is not truthy while `" "` is. Those are three different answers to “is an old secret configured?”

The stock controller runs both checkers.

`shopify_app` `app/controllers/shopify_app/webhooks_controller.rb` lines 4–14:

1. `WebhookVerification` before_action, the strict-base64 / `X-` header / `blank?`-filtered secrets check.
2. `params.permit!`, then `Registry.process` on `request.raw_post` and `request.headers.to_h`, the hex / lenient-base64 / unprefixed-header-wins check.

A failure in step 1 renders 401 in a before_action, so the action and `Registry.process` do not run. The library’s extra leniency (newline inside the base64, a request that carries only `Shopify-Hmac-Sha256`) is not reachable through this controller. It is reachable for any app that calls `Registry.process` itself. The library’s own registry test builds the header with `Base64.encode64`, which appends a newline, and still accepts it (`test/webhooks/registry_test.rb` around the `test_process_with_new_format_headers` setup). The gem’s controller tests use a strict base64 string with no newline (`test/shopify_app/controller_concerns/webhook_verification_test.rb`).

### Where the two verifiers disagree on a request the stock controller accepts

The body MAC can be valid under the `X-` header, which is all the surface checker looks at, while the deep handler still prefers the unprefixed headers for **topic and shop**. Those headers are outside the MAC.

A replay of a real delivery, with the original body and the original `X-Shopify-Hmac-Sha256`, plus an added `Shopify-Topic` and no `Shopify-Hmac-Sha256`, passes the surface checker. The deep lookup then takes `shopify-topic` because that key is present, and takes `x-shopify-hmac-sha256` because `shopify-hmac-sha256` is absent. Same split for `Shopify-Shop-Domain` versus `X-Shopify-Shop-Domain`.

The handler runs for the added topic, with the added shop string, over a body whose MAC was computed for a different delivery. The old-secret fallback applies to that MAC as well: a body signed with the retired secret is accepted for as long as `old_secret` / `old_api_secret_key` stay set. The rotation doc tells apps to set both (`shopify_app` `docs/shopify_app/authentication.md`, “Rotate API credentials”). Nothing in this version clears them.

### What Muse can check on our dev stores

On one of our dev apps, capture one real webhook delivery (body plus the headers Shopify sent) and record whether Shopify sent `X-Shopify-*`, `Shopify-*`, or both.

Replay that same body and the same `X-Shopify-Hmac-Sha256` at our own webhook URL three times:

- as captured;
- with only the unprefixed `Shopify-*` headers;
- with the original `X-Shopify-*` headers plus a `Shopify-Topic` naming a different topic this app actually registers, and a `Shopify-Shop-Domain` of our other dev store, and no unprefixed HMAC header.

Record the status and which job runs, and which shop string the handler logs. The interesting row is the third: 200, and the handler for the added topic, attributed to the other store.

Separately, with `old_secret` set to the previous dev-app secret and `secret` set to the current one, replay a delivery from before the rotation and one from after. Both should be accepted by this webhook stack. Hold that result next to the app-proxy check in seam 2. The proxy does not consult `old_secret`.

---

## 2. App-proxy signature

### Deepest checker

`shopify_app` `lib/shopify_app/controller_concerns/app_proxy_verification.rb` lines 11–37. There is no second implementation in `shopify-api-ruby`. `Utils::HmacValidator` is not on this path.

The protocol:

1. `Rack::Utils.parse_query` on the raw query string. That percent-decodes, and it turns `+` into a space. Duplicate keys become an array.
2. Delete the `signature` entry only. An `hmac` parameter is left in the message.
3. Build `key=value` for each pair. If the value is an array, join it with a comma. Sort those strings. Concatenate them with **no** separator.
4. Hex HMAC-SHA256 under `ShopifyApp.configuration.secret` only.
5. `secure_compare` against the deleted signature. No timestamp window. A signed `timestamp` is just another parameter.

The fixture in `test/shopify_app/controller_concerns/app_proxy_verification_test.rb` (`basic_query_string`, `query_string_complex_args`) signs the decoded form. `path_prefix=%2Fapps%2Fmy-app` is signed as `path_prefix=/apps/my-app`. A signer that HMACs the raw query, or that joins with `&`, or that uses the OAuth `encode_www_form` rules from seam 3, will not match this verifier.

### Collision inside that canonicalization

`foo=a,b` (one parameter whose value contains a comma) and `foo=a&foo=b` (two parameters) both become the signed string fragment `foo=a,b`. One signature verifies both query shapes. After the check, Rack exposes a `String` for the first shape and an `Array` for the second. The verifier and the parser do not hand the action the same value.

The historical app-proxy dialect that put the MAC in `hmac` and joined with `&` is not accepted. Missing `signature` returns false (lines 20–21). That dialect is gone. The collision above is the one this version still implements.

`old_secret` is not read. During the rotation window seam 1 still accepts webhooks signed with the retired secret. This checker rejects a proxy request signed with that same secret.

### What Muse can check on our dev stores

Open a real app-proxy URL on one of our dev stores (the storefront request Shopify signed). Then, without changing `signature`:

- repeat a parameter as two keys versus one comma-joined value;
- add a spare `hmac` parameter;
- replay the URL after the timestamp is old.

Record status and the params the action actually receives. Expect the comma pair to both pass and to parse differently. Expect a stale timestamp to pass.

Then rotate the dev app’s secret, leave `old_secret` set, and hit the proxy again with a request signed under the old secret (a URL captured before rotation) and one signed under the new secret. Compare with the webhook replays from seam 1. The expectation to confirm is: webhooks accept both secrets, the proxy accepts only the current one.

---

## 3. OAuth callback HMAC, then the code exchange

### Deepest checker

Same `HmacValidator` as seam 1, including the old-secret fallback. The signed string is not the raw query.

`shopify-api-ruby` `lib/shopify_api/auth/oauth/auth_query.rb` lines 33–42. `to_signable_string` keeps five fields, inserted in this order: `code`, `host`, `shop`, `state`, `timestamp`. `URI.encode_www_form` percent-encodes them and joins with `&`. Spaces become `+`. The hash order is already alphabetical, so the sort is implicit. Extra query keys are not in the string.

`shopify_app` `app/controllers/shopify_app/callback_controller.rb` lines 50–58 slices the request down to `:code, :shop, :timestamp, :state, :host, :hmac` before constructing `AuthQuery`. Rails has already decoded the query. The verifier then re-encodes. A signer that MACs the raw sorted query (values still in the encoding Shopify put on the wire) disagrees wherever decode-then-encode is not identity: `+` versus `%2B` versus space, raw `=` versus `%3D`, and `*` depending on the Ruby `URI` encoder. The `host` value is base64, so `+`, `/`, and `=` show up in real callbacks.

An extra parameter on a real callback is stripped before the MAC. The MAC still matches. The code exchange does not send that extra parameter.

### What happens after the MAC

`shopify-api-ruby` `lib/shopify_api/auth/oauth.rb` lines 62–91.

The MAC is checked first (line 66), with the old secret allowed. The state cookie must match (lines 69–73). The cookie itself was set in `begin_auth` with a 60 second expiry (line 40).

The token POST then uses `Context.api_secret_key` only (line 78). The old secret can satisfy the local MAC and still be the wrong `client_secret` for the token endpoint, or the reverse, depending on which side of the rotation Shopify’s token endpoint is on.

`expiring` is `1` only when `Context.expiring_offline_access_tokens` is true. The default in `lib/shopify_api/context.rb` line 71 is `false`, so the POST sends `expiring: 0` (oauth.rb line 80). The comment on that line says the flag applies to offline tokens only. It is sent for the online call as well. The non-expiring offline token is still the dialect this stack requests. Expiring offline tokens exist in this version (`CHANGELOG.md` for 16.0.0) and are opt-in.

`begin_auth` lines 42–50 still speaks the older install dialect: `grant_options[]` is `per-user` or an empty string. `ShopValidator.sanitize!` runs here (line 36). It does not receive `ShopifyApp.configuration.myshopify_domain`. The surface sanitizer does (seam 5).

The token POST does not set `follow_redirects: false`. Seam 6.

### Legacy route still mounted

`shopify_app` `config/routes.rb` lines 13–27. The comment is “Kept to prevent apps relying on these routes from breaking.” `GET login` and `GET auth/shopify/callback` stay routed even when the app configured different paths, and the callback stays routed when the app has switched to token exchange (seam 7). The callback action is the full code exchange, not a stub.

### What Muse can check on our dev stores

Complete an install on a dev store and capture the callback query.

- Append an extra parameter and replay the callback at our own app within the state-cookie window. Record whether the MAC still passes and a session is stored. That shows the allowlist.
- Log `AuthQuery#to_signable_string` next to the raw query with `hmac` removed and the remaining pairs sorted. Any difference is the decode/re-encode gap. A failed install HMAC is the live symptom.
- With `expiring_offline_access_tokens` left at the default, record the token response (`expires_in` / `refresh_token` absent versus present). Then turn the flag on and install again. The two token shapes are the legacy and current dialects of the same endpoint.

---

## 4. Session JWT, then token exchange

### Deepest checker

`shopify-api-ruby` `lib/shopify_api/auth/jwt_payload.rb` lines 9–50 and 76–91.

`JWT.decode` with algorithm pinned to HS256 and `leeway: 10`. The leeway covers `exp`, `nbf`, and `iat`. The tests accept `exp` eight seconds in the past and `nbf` eight seconds in the future (`test/auth/jwt_payload_test.rb`).

Decode tries `Context.api_secret_key`. On `InvalidJwtTokenError`, if `Context.old_api_secret_key` is truthy, it tries that key (line 28). This predicate is not the HMAC one. `""` skips the HMAC fallback and also skips this one (`""` is not truthy). `" "` is truthy, so the JWT path tries it and the webhook surface checker drops it as `blank?`.

`aud` must equal the current `Context.api_key` (line 44). Rotating the API key invalidates tokens. Rotating only the secret does not, while the old secret remains configured.

`shop` / `shopify_domain` (lines 47–51) is `@dest.gsub("https://", "")`. That strips one literal prefix. It does not downcase, does not strip `http://` or `HTTPS://`, does not remove a path, and does not run `ShopValidator`. The checkout-extension fixture in the same test file uses a dest that is already a bare host and an `iss` ending in `/checkouts`, with `sub` a customer GID. Admin tokens use `https://…` and a numeric `sub` whose `iss` ends in `/admin`. One class accepts both dialects. `shopify_user_id` (lines 83–91) returns the numeric sub only for the admin dialect. Session ids do not use that helper (below).

`shopify_app` `lib/shopify_app/controller_concerns/with_shopify_id_token.rb` lines 31–36 subtracts another 5 seconds from `exp` for its own refresh clock. The library will still accept the token for 10 seconds after `exp`. The app’s clock and the library’s clock are not the same window.

### Where the token is read

Same file, lines 40–46. The Authorization header wins (`Bearer` at the start). If it is absent, `params["id_token"]` is the token. The query-string dialect is still live.

`shopify_app` `lib/shopify_app/controller_concerns/csrf_protection.rb` lines 6–14 skips Rails CSRF when `jwt_payload` is present. A token from the query string, including one that verifies only under the old secret, is enough.

### Token exchange ignores the shop argument and does not sanitize dest

`shopify-api-ruby` `lib/shopify_api/auth/token_exchange.rb` lines 29–63.

`exchange_token` parses the session token, takes the shop from `jwt_payload.shop`, and logs that the `shop:` argument is deprecated and ignored (removed in v17, per the log string). `shopify_app` `lib/shopify_app/auth/token_exchange.rb` lines 16–33 still passes `shop: domain`.

The POST body uses `Context.api_secret_key` only (line 54). `subject_token` is the session JWT. Offline requests send `expiring: 0` unless the context flag is on (lines 61–63), the same default as the OAuth code exchange.

The HTTP client builds `https://#{api_host || session.shop}` (`lib/shopify_api/clients/http_client.rb` lines 16–28). `exchange_token` never calls `ShopValidator.sanitize!`. `migrate_to_expiring_token` does (token_exchange.rb lines 104–105). `begin_auth`, refresh, and client credentials do. This one path posts `client_id` and the current `client_secret` to whatever host is left after the `https://` strip.

A session token that verifies under the retired secret still reaches that POST. Its `dest` selects the host.

`follow_redirects` is left unset on this POST. Seam 6.

### Second token-exchange dialect, still shipped

`migrate_to_expiring_token` (lines 98–114) posts the non-expiring offline access token as `subject_token`, with `subject_token_type` set to the offline-access-token URN, `requested_token_type` the same URN, and `expiring: "1"` (a string, where `exchange_token` sends an integer). The shop on this path is sanitized. The subject is a long-lived admin token, not an id token.

### Session id dialects

`shopify-api-ruby` `lib/shopify_api/utils/session_utils.rb` lines 19–66.

Embedded, and a token is present: session id is `offline_{shop}` or `{shop}_{sub}` using the raw `sub` and the unsanitized shop. Embedded, and no token: fall back to the `shopify_app_session` cookie (lines 24–29). Non-embedded: cookie only.

`{shop}_{sub}` for an admin token is `{shop}_{numeric id}`. For a checkout token it is `{shop}_{gid://…}`. Those are different rows. Case in `dest` is preserved, so `offline_Shop.myshopify.com` and `offline_shop.myshopify.com` are different ids. `ShopifyApp::Utils.sanitize_shop_domain` downcases. The id builder does not.

The cookie value is whatever `Session.from` stored (`offline_{shop}` or `{shop}_{user id}` from the token response). The JWT path recomputes the id from claims. They name the same row only when shop string and user id string match exactly.

### What Muse can check on our dev stores

On a dev app with `old_api_secret_key` set, confirm a session token issued before rotation still activates a session, and a token ten seconds past `exp` still does, while the app’s own `jwt_expire_at` has already moved on.

In a unit test, not against Shopify, sign a token with the configured old secret whose `dest` is a listener we run, call `exchange_token`, and record the request host and whether the JSON body contains the current client secret. Compare `JwtPayload#shop`, `ShopifyApp::Utils.sanitize_shop_domain`, and `ShopValidator.sanitize!` on that same `dest` string, and on a real `dest` copied from a dev-store session token (admin form and, if we have one, a checkout-extension form).

Pass `shop:` of our other dev store into `exchange_token` together with a token whose `dest` is the first store. The POST host should follow `dest`. The argument is still accepted and discarded.

With the context flag off, record whether the offline token Shopify returns has `expires_in`. That is the legacy non-expiring dialect, requested by the current exchange path.

---

## 5. Two shop canonicalizers

The surface of `shopify_app` and the OAuth/token poster in `shopify-api-ruby` do not parse a shop string the same way. JWT `dest` (seam 4) is a third parser.

### Surface

`shopify_app` `lib/shopify_app/utils.rb` lines 14–26 and 83–91. Used by sanitized params, the embedded-host check, `jwt_shopify_domain`, and `EnsureInstalled#current_shopify_domain`.

- Downcases, then Addressable.
- Trusts `shopify.com`, `myshopify.io`, `myshopify.com`, `spin.dev`, `shop.dev`, plus `configuration.myshopify_domain`.
- No hostname character class. No rejection of `@` in this method (the embedded-host wrapper adds its own, below).
- If the host’s first label is `admin` and the registrable domain is trusted, the shop is `uri.path.split("/").last + ".myshopify.com"`. The last segment, not the segment after `/store/`. No handle regex. A trailing slash happens to work because `String#split` drops the trailing empty field. A path with more segments does not.

`test/shopify_app/utils_test.rb` asserts that `admin.shopify.com/some_shoppe_over_the_rainbow` is accepted. There is no `/store/` in that path. The same test file only checks that a `/store/shop1/apps/…` URL is truthy. It does not assert which shop came out.

### Deep poster

`shopify-api-ruby` `lib/shopify_api/utils/shop_validator.rb` lines 9–21 and 110–123. Used by `Oauth.begin_auth`, `RefreshToken.refresh_access_token`, `ClientCredentials.client_credentials`, `TokenExchange.migrate_to_expiring_token`, and `Auth.embedded_app_url`. Not used by `TokenExchange.exchange_token`.

- Rejects `@` before parsing (line 92).
- Hostname must match `[a-z0-9_-]+(\.[a-z0-9_-]+)*\.?`.
- Unified admin: the segment **after** `/store/`, and that segment must match `[a-z0-9][a-z0-9-]*` (no underscore, no dot).
- `begin_auth` does not pass `myshopify_domain`. A custom domain that only exists on `ShopifyApp.configuration.myshopify_domain` is trusted by the surface and rejected here. `spin.dev` and `shop.dev` are on both built-in lists.

`test/utils/shop_validator_test.rb` lines 96–127 lock the split:

- `https://admin.shopify.com/store/shop1/apps/cool_app_hansel` sanitizes to `shop1.myshopify.com`.
- The same shape with the last segment taken, which is what `ShopifyApp::Utils` does, would be `cool_app_hansel.myshopify.com`. Underscore is legal in that last-segment result and illegal in `STORE_HANDLE_REGEX`.
- `https://admin.shopify.com/apps/cool-app`, `https://admin.shopify.com`, and `…/store/bad_handle` are rejected here. The surface accepts `admin.shopify.com/some_shoppe_over_the_rainbow`.

### Embedded host, a third twist on the same string

`shopify_app` `lib/shopify_app/controller_concerns/embedded_app.rb` lines 20–23 and 52–74.

When the code mints a `host` parameter from the shop it uses `Base64.encode64`, which inserts a newline. When it consumes `host` it uses `Base64.decode64` (lenient) and then `Base64.strict_encode64` before calling `Auth.embedded_app_url`. Producer and consumer in the same module do not use the same base64 dialect. `decode64` hides the newline. A strict consumer would not.

The phishing check (lines 59–67) asks `ShopifyApp::Utils`, and only if `unsafe_embedded_host?` is false. The API check inside `embedded_app_url` (`lib/shopify_api/auth.rb` lines 30–50) asks `ShopValidator` after an authority regex that allows only hostname characters and an optional port. Both can return a shop for one admin URL and not return the same shop. The redirect target is the raw decoded host plus `/apps/{api_key}` (auth.rb line 35), not either sanitized shop. A non-nil result from both sanitizers is treated as safe even when the shops they produced differ.

`SessionsController#start_install` (`app/controllers/shopify_app/sessions_controller.rb` lines 53–57) takes `sanitized_shop_name.split(".").first` from the surface sanitizer and builds `https://admin.{domain}/store/{that}/oauth/install`. A shop string the surface parsed as the last path segment becomes the store handle in the install URL. `begin_auth` would have sent a different handle.

### Client-assertion audience is a fourth shop grammar

`shopify-api-ruby` `lib/shopify_api/auth/client_assertion.rb` lines 21–22 and 69–87.

The default `aud` is `https://{host}/admin/oauth/access_token` where `host` must already be `{handle}.myshopify.com`, ASCII-lowercased with `tr("A-Z", "a-z")` (not Unicode casefold). The handle may contain underscores (`[a-z0-9_-]`). `spin.dev`, `shop.dev`, `myshopify.io`, and admin URLs are rejected by `audience_for`.

`ClientCredentials.client_credentials` (`lib/shopify_api/auth/client_credentials.rb` lines 40–66) posts to `ShopValidator.sanitize!(shop)`, which accepts those other domains and rewrites admin URLs. A caller-supplied `audience:` skips `audience_for` and is only checked for being a non-empty string (lines 85–87). The poster does not check that `aud` equals the URL it is about to call. Shopify’s token endpoint does, and reports a mismatch as `invalid_client` (the comment at the top of `client_credentials.rb`).

### What Muse can check on our dev stores

Feed these strings to both sanitizers in a console on the dev app and record both outputs:

- `https://admin.shopify.com/store/<our-dev-store>/apps/<our-app>`
- `admin.shopify.com/<our-dev-store>` (no `/store/`)
- `https://admin.shopify.com/store/<our-dev-store>_handle` if we have a handle that uses an underscore, otherwise any handle with an underscore
- the dev app’s `myshopify_domain` if it is not `myshopify.com`

Then hit our own login with `shop` set to the admin URL that includes `/apps/…`, once under the legacy OAuth strategy and once under managed install (`start_install`). Record the store handle in the redirect. The surface parser and `begin_auth` should not name the same store for the `/apps/…` URL.

For client assertion, build an assertion with the default audience for `{handle}.myshopify.com` and post `client_credentials` with the shop set to the admin URL of that same dev store. Record whether the local call raises, and whether Shopify answers `invalid_client`. That is our own token endpoint on our own shop.

---

## 6. Redirect policy on credential posts

`shopify-api-ruby` `lib/shopify_api/clients/http_request.rb` line 16. `follow_redirects` defaults to `nil`, which leaves the decision to HTTParty, including any global default the app set.

`lib/shopify_api/auth/client_credentials.rb` lines 61–67 sets `follow_redirects: false` and, for an assertion, `suppress_inherited_http_auth: true`. The v16.4.0 changelog states the limit in one sentence: this is the client-credentials request only. `Oauth.validate_auth_callback`, both `TokenExchange` posts, and `RefreshToken.refresh_access_token` still post the client secret under HTTParty’s default redirect policy. A 307 or 308 forwards that body. The client-credentials path raises `HttpResponseError` and does not follow.

`lib/shopify_api/clients/http_client.rb` lines 74–78 implements the refusal only when `follow_redirects == false`.

The generated rotation job is an older dialect of the same POST. `shopify_app` `lib/generators/shopify_app/rotate_shopify_token_job/templates/rotate_shopify_token_job.rb` lines 10–18. `Net::HTTP.post_form` to `https://#{shop}/admin/oauth/access_token` with `client_id`, `client_secret` (current secret only), `refresh_token`, and the current `access_token`. No `grant_type`. Form body, not JSON. Shop string taken from the database with no `ShopValidator`. `Net::HTTP` does not follow redirects unless the app added that. The modern refresher (`lib/shopify_api/auth/refresh_token.rb` lines 24–45) sends JSON, `grant_type=refresh_token`, a sanitized shop, and the current secret, and it will follow redirects.

Three refresh dialects ship in this pair of versions: the form job, `RefreshToken.refresh_access_token`, and `migrate_to_expiring_token`.

### What Muse can check

Unit-test only, against a local listener that answers 307. Call `client_credentials`, `validate_auth_callback` (or a direct token POST through `Oauth`), `exchange_token`, and `refresh_access_token`. Record which ones open a second connection to the `Location`. Do not point this at Shopify. The changelog already names the split. The test confirms the installed gems still match it.

---

## 7. Auth surface: which dialect is still routed

### Strategy switch

`shopify_app` `app/controllers/concerns/shopify_app/ensure_has_session.rb` lines 10–18.

`use_new_embedded_auth_strategy?` (`lib/shopify_app/configuration.rb` lines 134–136) is `new_embedded_auth_strategy && embedded_app?`. On: include `TokenExchange`, one around_action. Off: include `LoginProtection`, plus `login_again_if_different_user_or_shop` and the App Bridge reauthorize header. The legacy concern is the default whenever the flag is off or the app is not embedded. New apps generated by this gem set the flag true (`test/generators/install_generator_test.rb`). Existing apps do not get that by upgrading.

`EnsureInstalled` (`app/controllers/concerns/shopify_app/ensure_installed.rb` lines 20–26) has the same split. The flag-off branch validates the offline session with a REST `GET shop` (lines 73–81). The flag-on branch never does that check.

`SessionsController` always includes `LoginProtection` (`app/controllers/shopify_app/sessions_controller.rb` line 5), including when the new strategy is on. `authenticate` (lines 41–50) branches to managed install or to `Oauth.begin_auth`. The OAuth callback route from seam 3 stays mounted either way. A session stored by that callback uses the id `offline_{shop}` / `{shop}_{user}`, which token exchange later loads if the JWT’s shop string matches exactly (seam 4). The legacy install path still writes the row the new path reads, and it writes a non-expiring token unless the context flag is on.

`LoginProtection` and `EnsureInstalled` refuse to be combined (login_protection.rb lines 8–16, ensure_installed.rb lines 8–16). The gem treats that mix as undefined. The strategy flag is the supported way to pick one. The callback route is outside that pick.

### Cookie fallback versus token

`LoginProtection#current_shopify_session` (lines 53–68) calls `SessionUtils.current_session_id`, which falls back to the encrypted `shopify_app_session` cookie when the app is embedded and no id token was sent.

`TokenExchange`’s `current_shopify_session_id` (`lib/shopify_app/controller_concerns/token_exchange.rb` lines 44–48) calls `session_id_from_shopify_id_token` only. No cookie fallback. A browser that still holds the OAuth cookie and has lost the id token is a session under `LoginProtection` and a redirect under `TokenExchange`.

`login_again_if_different_user_or_shop` (login_protection.rb lines 246–253) compares `params[:shop]` to `current_shopify_session.shop` as raw strings, and only when `params[:shop]` is a `String`. The sanitized shop is not the string in that comparison. Case, an `https://` prefix, or an admin URL in `params[:shop]` looks like a different shop and forces a new login. An array (duplicate `shop` keys) skips the check.

### Private-app branch

`login_protection.rb` line 271: `return ShopifyAPI::Context.load_private_session if ShopifyAPI::Context.private?`.

`shopify-api-ruby` v16.4.0 still has `Context.private?` (`lib/shopify_api/context.rb` lines 152–154) and still rejects OAuth and token exchange when it is true (`oauth.rb` line 34, `token_exchange.rb` lines 34–35). `load_private_session` is not defined anywhere in v16.4.0. The branch is still taken. It raises `NoMethodError` instead of loading a session or falling through to the cookie.

### What Muse can check on our dev stores

On one dev app, leave `new_embedded_auth_strategy` false and walk install through `/auth/shopify/callback`. On the other, set it true and install through managed install. Then, on the flag-on app, call the legacy callback route directly after a real OAuth bounce (our own app, our own store) and record whether a session row appears and whether a later token-exchange request loads that same row.

On the flag-off app, drop the id token, keep the `shopify_app_session` cookie, and reload. On the flag-on app, do the same. Record which one still activates a session.

Send `shop` twice as our dev store’s domain with different case, and once as the admin URL of that store, while a session exists. Record whether `login_again_if_different_user_or_shop` bounces.

Do not enable `is_private` on a store we care about. If it is already on in a scratch app, one request is enough to confirm the missing `load_private_session` raises rather than authenticating.

---

## Summary

| Seam | Legacy path still shipped | Disagrees with |
| --- | --- | --- |
| Webhook headers | `x-shopify-*` still verified; unprefixed `shopify-*` wins when both are present | Surface checker reads only the `X-` HMAC. Topic and shop are outside the body MAC, so the winning header is unsigned |
| Webhook secrets | `old_api_secret_key` / `old_secret` accepted with no expiry | App proxy uses the current secret only. The three “is the old key set?” checks are not the same predicate |
| Webhook MAC encoding | Lenient `Base64.decode64` then hex, in the library | Strict base64 string compare, in the gem. Stock controller requires the strict check first |
| App proxy | Decoded, comma-joined, no separator, `signature` only, no freshness | OAuth HMAC (`&`, re-encoded, fixed field list). Two query shapes share one signature |
| OAuth HMAC | Five-field allowlist, decode then `URI.encode_www_form`, old secret accepted locally | A raw full-query signer. Token POST sends only the new secret, and `expiring: 0` by default |
| OAuth routes | `GET /login` and `GET /auth/shopify/callback` always mounted | Token-exchange strategy. The callback still writes the session row the new path reads |
| JWT | Old secret, 10s leeway, query-string `id_token`, `dest` with a literal `https://` strip | App refresh clock (5s early). `ShopValidator`. CSRF treats any accepted token as the session |
| Token exchange | `shop:` still accepted and ignored. Non-expiring offline tokens still requested. `migrate_to_expiring_token` still posts the old token | `begin_auth` / refresh / client credentials, which sanitize the shop. Client credentials, which refuses redirects |
| Shop string | `ShopifyApp::Utils` last path segment | `ShopValidator` segment after `/store/`, plus a handle regex. Same admin URL, two shops |
| Credential POST | OAuth, both token-exchange calls, and refresh follow HTTParty redirects | `client_credentials`, which does not. The generated rotate job is a third, form-encoded dialect |
| Session | Cookie fallback and `LoginProtection` when the strategy flag is off. Private-app branch still taken | Token exchange, cookie not consulted. `Context.load_private_session` is gone in v16.4.0 |
