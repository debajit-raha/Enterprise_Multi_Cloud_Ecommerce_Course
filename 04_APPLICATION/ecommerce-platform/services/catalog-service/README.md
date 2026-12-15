# catalog-service — Catalogue bounded context

Catalogue service on DynamoDB single-table access patterns with product API, transactional
outbox rows in the same table and OAuth2 resource-server security validated against Keycloak.

## API

- `GET /v1/products?category=&status=ACTIVE&limit=20&cursor=` — GSI1 query (status partition,
  category prefix), cursor pagination
- `GET /v1/products/{productId}`
- `GET /v1/products/by-sku/{sku}`
- `POST /v1/products` — `Idempotency-Key` required; atomic conditional write of product item, SKU
  uniqueness item, idempotency item and `catalog.product.created.v1` outbox item
- `PUT /v1/products/{productId}` — full replacement with version check; supports SKU change with
  atomic old-SKU deletion/new-SKU conditional put; writes `catalog.product.updated.v1`
- `PATCH /v1/products/{productId}` — partial update with version check; writes
  `catalog.product.updated.v1`
- `DELETE /v1/products/{productId}` — soft archive with `If-Match: <version>` and optional
  `reason`; idempotent if already archived; writes `catalog.product.archived.v1`

Single-table layout (`ecom-catalog-<env>`):
- `PK=PRODUCT#<id>, SK=METADATA` product item with `GSI1PK=STATUS#<status>`,
  `GSI1SK=CATEGORY#<category>#<createdAt>#<productId>`
- `PK=SKU#<sku>, SK=UNIQUENESS` conditional SKU uniqueness item
- `PK=IDEMPOTENCY#<key>, SK=REQUEST` request hash + product ID
- `PK=OUTBOX#<eventId>, SK=EVENT` transactional outbox item (Kafka relay is a later slice)

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `GET /v1/products` and `GET /v1/products/**` require `SCOPE_catalog.read`.
- `POST/PUT/PATCH/DELETE` on `/v1/products/**` require `SCOPE_catalog.write`.
- All other routes are denied by default (`anyRequest().denyAll()`).
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/catalog-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `catalog-service`). Tokens must contain
  the configured issuer (normalised without a trailing slash) and audience.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope
  returns `403 FORBIDDEN`; both include the request correlation ID.

## Local DynamoDB Local (official AWS emulator)

```bash
docker run --rm -d --name ecom-catalog-dynamodb \
  -p 127.0.0.1:18000:8000 \
  amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86 \
  -jar DynamoDBLocal.jar -inMemory -sharedDb
```

Run with local auto-create enabled (production uses IaC table definition; default auto-create is
false):

```bash
cd services/catalog-service
CATALOG_DYNAMODB_ENDPOINT=http://127.0.0.1:18000 \
CATALOG_AUTO_CREATE_TABLE=true \
CATALOG_TABLE_NAME=ecom-catalog-local \
./gradlew --no-daemon bootRun
```

## Local Keycloak for manual HTTP smoke

Start Keycloak dev mode (pin the tested digest) with loopback HTTP:

```bash
docker run --rm -d --name ecom-catalog-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `catalog-proof`, public client `catalog-service` (audience
mapper `catalog-service`, optional scopes `catalog.read` and `catalog.write`) and users
`admin-user`/`reader-user`/`writer-user` through the Keycloak Admin REST API. For manual smoke,
configure the same realm/client/scopes/users and request a token from
`http://127.0.0.1:18080/realms/catalog-proof/protocol/openid-connect/token`.

Run service against Keycloak and DynamoDB Local:

```bash
cd services/catalog-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/catalog-proof \
OAUTH_AUDIENCE=catalog-service \
CATALOG_DYNAMODB_ENDPOINT=http://127.0.0.1:18000 \
CATALOG_AUTO_CREATE_TABLE=true \
CATALOG_TABLE_NAME=ecom-catalog-local \
./gradlew --no-daemon bootRun
```

Smoke create with a bearer token carrying `catalog.read catalog.write`:

```bash
TOKEN='<access-token>'
curl -i -X POST http://localhost:8080/v1/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-product-001' \
  -H 'X-Correlation-Id: local-catalog-1' \
  -d '{"sku":"SKU-001","title":"Demo Product","priceAmountMinor":1299,"currency":"USD","category":"books"}'

curl -i http://localhost:8080/v1/products?limit=5
# -> 401 UNAUTHENTICATED Problem Details without Authorization
curl -i http://localhost:8080/health/live
# -> 200 with no token
```

Out of scope for this slice: DynamoDB Streams/outbox Kafka relay, Terraform table/GSI and
Keycloak/IAM IaC, real AWS DynamoDB cloud verification (requires approved account/region/budget),
production identity-provider federation, fine-grained ownership rules beyond API scopes,
observability stack integration and cloud deployment. DynamoDB Local is the official local
emulator and Keycloak is a real local OIDC provider; both are real local dependencies, not mocks.
Cloud behavior remains unverified until the approved AWS lab runs.
