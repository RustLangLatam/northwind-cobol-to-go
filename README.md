# northwind-cobol-to-go

The 13 COBOL programs of the [Northwind IBM i COBOL legacy application](https://github.com/ZodandSons/northwind-ibmi-cobol-legacy-application) (commit `1b12bbb76c7176247abbe58dfd87da40549767c4`, GPL-3.0) migrated by Milton Prism to 13 Go gRPC microservices and an HTTP/JSON api-gateway, over the existing Db2 for i schema.

[`deliverable.zip`](deliverable.zip) is the package exactly as Milton Prism froze and certified it on 2026-12-26: Go code, Dockerfiles, `docker-compose.yaml`, Kubernetes manifests, `docs/openapi.yaml` and an install guide. [`manifest.json`](manifest.json) lists every file in it with its size, SHA-256 and origin, and [`verify.py`](verify.py) checks both.

Milton Prism's own verdict on it: "Builds and passes the tests that ran; functional equivalence not checked."

![Milton Prism file viewer on generated Go code of nwc600](docs/images/file-viewer.png)

The frozen deliverable in the Milton Prism file viewer: 2,542 files, each marked with its origin (2,155 assembled, 288 generated, 80 skeleton, 18 changed, 1 pipeline; in `manifest.json` the origins are `ASSEMBLED`, `GENERATED`, `SKELETON`, `REWRITTEN` and `PIPELINE`). Open here is `core/services/nwc600/application/service.go`, the generated port of the order-entry program `NWC600`: `priceOne` is the COBOL paragraph `3100-PRICE-ONE`, with decimal arithmetic from [cobolnum-go](https://github.com/RustLangLatam/cobolnum-go) and a `PORT-NOTE` that declares one deviation from the original. The verification panel at the bottom shows the tree verification passed and the recorded vulnerability scan found nothing.

## What this is

- **Source.** 13 COBOL programs (11 interactive, 2 batch), with their DDS files, copybooks and CL programs. Milton Prism measured 100.0% of the COBOL, DDS and CL source: 6,373 lines in 62 files (COBOL 4,315 lines in 28 files, DDS 1,518 in 29, CL 540 in 5). The repository has 75 files and 7,067 lines in all; its shell files have no analyzer.
- **Target.** One Go gRPC service per program (`nwc100`, `nwc190`, `nwc200`, `nwc300`, `nwc400`, `nwc490`, `nwc500`, `nwc510`, `nwc520`, `nwc600`, `nwc610`, `nwc620`, `nwc700`), laid out mostly as hexagonal (`domain`, `application`, `ports`, `infrastructure`; `nwc510` has no `ports` folder, and the gRPC handlers of `nwc300`, `nwc400` and `nwc510` sit in their own top-level folder), fronted by an api-gateway that transcodes HTTP/JSON to gRPC. `docs/openapi.yaml` in the package describes the gateway's 88 routes.
- **Database.** The customer's existing Db2 for i schema, used as it is: no DDL, no migrations, no seed data and no database container. Each table has one owning service; the other services read and write it through the owner's gRPC calls, over TLS with a per-peer access token (the package README lists the 3 tables that more than one program writes, and who owns them).
- **How it was made.** An LLM-based agent wrote the service code, one agent run per service, with up to three services running in parallel. Milton Prism accepted each service only after its gates passed, then built, vetted, tested and scanned the whole tree, froze it and certified the result.

| Measured fact | Figure |
|---------------|--------|
| Services generated | 13 of 13 planned |
| Tests (whole tree, `go test -json -count=1 ./...`) | 645 passed (570 top-level tests and 75 subtests), 0 failed, 0 skipped |
| Methods with no declared gap | 643 of 651 |
| Declared gaps (`PORT-GAP`) | 8 |
| Declared deviations (`PORT-NOTE`) | 56 markers in the code; 53 counted by the generation record, 55 listed in the package README (see [Known limits](#known-limits)) |
| `go build`, `go vet`, `go test`, `go mod verify`, `govulncheck` | all exited 0 (go1.27.5) |
| Dependencies | 61 components, 0 known vulnerabilities in the local OSV store dated 2026-12-25 |
| Secret scan | no delivered file matched the secret rule set |
| Files in the deliverable | 2,542, all matching the manifest |

The figures come from Milton Prism's signed record of this package, from the panel screenshots below and from the package itself.

### Independent re-check

Before publishing, the ZIP and manifest were downloaded again and checked against the certified SHA-256 values under [Certificate and verification](#certificate-and-verification), and the unpacked package was rebuilt outside Milton Prism with go1.27.5 on linux/amd64:

| Command | Result |
|-------------------------------------|--------|
| `python3 -I verify.py <unpacked-dir>` (from this repository's root) | `OK`: 2,542 files in the manifest, the ZIP and the unpacked tree, all matching |
| `go build ./...` (from the unpacked package, as the two rows below) | exit 0 |
| `go vet ./...` | exit 0, no findings |
| `go test -json -count=1 ./...` | exit 0, 645 tests passed (including subtests), 0 failed, 0 skipped |

## Screenshots

All screenshots come from the Milton Prism web panel. The panel's top bar and its bottom status bar (page path) are cropped out.

![Analysis Flow with three selected nodes](docs/images/analysis-flow.png)

**Analysis, Flow.** The dependency graph draws 61 of 62 nodes: 17 of 18 programs and CL members, 44 of 44 copybooks and DDS files. Three nodes are selected (`NWC600`, `NWC620` and the CL program `NWC000C`), so only their edges stay lit. The side panel lists what `NWC000C` runs in its job, each with its file and line in `qclsrc/nwc000c.clp`.

![Analysis verdict](docs/images/analysis-verdict.png)

**Analysis, Verdict.** Measured coverage is 100.0%. The 13 COBOL programs are classified as 11 interactive and 2 batch, with 15 copybooks. The structural score is withheld ("No score and no band"), because the calculation is not calibrated for COBOL. The panel also counts 255 GO TO in 2,127 statements, 0 ALTER, 0 dynamic CALLs and 3 shared writes. Its "Modularity Q 0.00" (flagged as a low-confidence partition) is the analysis' own Q, computed on its own partition, not on the 13-service plan, whose Q 0.349 is in the next screenshot.

![Migration plan](docs/images/migration-plan.png)

**Migration plan.** 13 services, with their owned resources, the services each one depends on, and complexity. There are 0 foreign keys between services and 21 dependencies between services. Graph modularity is Q 0.349, and the plan's low-modularity flag asks for a review. Total complexity is 792.68 points.

![Migration verdict](docs/images/migration-verdict.png)

**Migration verdict.** Ready: "Builds and passes the tests that ran; functional equivalence not checked." 13 of 13 services generated and verified, 643 of 651 methods with no declared gap, 8 declared gaps, 53 declared deviations in the generation record, 645 tests passed and 0 failed, no secrets in the freeze. The stepper's 2 h 42 min is the last generation pass (10 services); `nwc100`, `nwc190` and `nwc300` were generated earlier the same day. The Consumption box shows the tokens reported for all runs. Source COBOL on Db2, target Go on Db2 for i, existing schema unchanged, 13 gRPC services with an API gateway.

![Migration attestation](docs/images/certificate.png)

**Migration attestation.** The full-plan policy passed. Claims C1 to C7 and C9 are measured and C8 is not. The identifier rows of the attestation header are cropped out. The panel gives a different cause for C8 than the signed record; the signed reason is quoted under [Known limits](#known-limits).

## What is in deliverable.zip

| Path | Contents |
|------|----------|
| `core/services/<name>/` | The 13 services, mostly in `domain`, `application`, `ports` and `infrastructure` (see [What this is](#what-this-is) for the exceptions), with gRPC handlers, Db2 repositories, peer clients and tests |
| `core/cmd/<name>-services/` | One entry point per service, with its `.env.example` |
| `core/shared/` | Code shared by the services |
| `api-gateway/cmd/gateway/` | The HTTP/JSON to gRPC gateway |
| `pkg/` | Platform packages: `db2access` (the Db2 for i adapter), `screenstate` (sealed screen state for interactive programs), `gateway`, `config`, `log`, generated protobuf code |
| `protobuf/` | The `.proto` contracts and `buf` configuration |
| `docs/openapi.yaml` | The REST API of the gateway (88 routes) |
| `deploy/` | Per service: a Dockerfile, Kubernetes manifests, secret templates and, for services that call others, the peer folder. For the gateway: a Dockerfile and the TLS folders |
| `docker-compose.yaml`, `Makefile` | Compose file for the 13 services and the gateway; build targets |
| `vendor/` | All Go dependencies, so the images build offline |
| `README.md` | The package's own guide: services, table ownership, configuration, ports, routes, and every declared difference from the original with its file and line |

## Install

The full procedure is in the package `README.md` (section "Install and run") and `deploy/README.md`. In short:

1. **Unpack and verify.** From this repository's root:
   ```sh
   unzip deliverable.zip -d northwind-go
   python3 -I verify.py northwind-go
   cd northwind-go
   ```
2. **Secrets and certificates per service.** For each of the 13 services, `cp deploy/<service>/secret.env.example deploy/<service>/secret.env` and fill it in (`DB2_PASSWORD`). Put `tls.crt` and `tls.key` in `deploy/<service>/tls/` and a metrics bearer token as `deploy/<service>/metrics/token`. A service that calls others also needs, in `deploy/<service>/peers/`, the CA of their certificates as `ca.crt` and one access token per peer as `<peer>.token`. The gateway needs its own `tls.crt` and `tls.key` and the services' CA as `deploy/api-gateway/upstream-ca/ca.crt`.
3. **Screen state key.** The 11 interactive services sign the screen state they hand to the client with `SCREEN_STATE_KEY`. Compose reads it from a `.env` file next to `docker-compose.yaml`:
   ```sh
   umask 077
   echo "SCREEN_STATE_KEY=$(openssl rand -base64 32)" >> .env
   ```
   Every service of one deployment must use the same value.
4. **Values only the operator knows.** Set them in each service's `environment:` block of `docker-compose.yaml` (or the Kubernetes ConfigMaps); `deploy/README.md` says the same. The services refuse to start while `SERVICE_TIME_ZONE` (the IANA zone of the source system, for example `Europe/Madrid`), `DB2_COMMIT_MODE`, `DB2_CCSID` (the default CCSID of your IBM i job) or `AUTH_TOKEN_PUBLIC_KEY` (the Ed25519 public key of your token issuer, not a secret) is empty or `SET_ME`. `DB2_HOST`, `DB2_USER` and `DB2_LIBRARY` ship as placeholders that are not refused at start: replace them, with the TLS settings of your IBM i database host server (port 9471 by default). The package README has the full table of variables.
5. **Run.**
   ```sh
   docker compose up --build
   ```
   The gateway listens on `https://localhost:8080`; the services on 127.0.0.1 ports 50051 to 50063. The images build offline from `vendor/`; the only download is two base images pinned by digest (the package README explains an air-gapped install).
6. **Call the gateway.** Every request carries a bearer token from your issuer, and `docs/openapi.yaml` describes every route and its JSON body. For example:
   ```sh
   curl --cacert "$GATEWAY_CA" -H "Authorization: Bearer $TOKEN" https://localhost:8080/screens/nwc100
   ```

Building and testing outside Docker needs Go 1.27 or newer: `go build ./... && go test ./...`.

## Known limits

- **Functional equivalence was not checked.** The code builds and passes its 645 tests, and the generating agent wrote those tests (every test file in `core/` has origin `GENERATED` in the manifest). No comparison with the output of the original programs was run for this release.
- **No run against a real IBM i in this release.** The tests ran with no IBM i host. The services have not been run against a Db2 for i host for this release.
- **8 declared gaps.** Behaviour of the original that the port does not reproduce, each explained at its line:

  | Service | Gap | Where |
  |---------|-----|-------|
  | nwc190 | The program rpc cannot run the 5250 dialogue and hands LK-KEY back unchanged | `core/services/nwc190/infrastructure/grpc_handlers/program_handler.go:24` |
  | nwc200 | Equal names may list in another order than the logical file EMPMSTL1 gives | `core/services/nwc200/application/list.go:34` |
  | nwc490 | Selection happens on the screen rpcs, not in the program rpc | `core/services/nwc490/application/service.go:136` |
  | nwc490 | The chosen product is re-read through the master's owner | `core/services/nwc490/application/service.go:370` |
  | nwc520 | The Nwc520 rpc runs only the start sequence, not the dialogue | `core/services/nwc520/application/service.go:16` |
  | nwc600 | No spool directory means no invoice file is produced | `core/services/nwc600/invoice/sink.go:48` |
  | nwc600 | Stock relief can fail when another job keeps changing the product | `core/services/nwc600/application/service.go:446` |
  | nwc700 | Arrival order of equal sort keys is the key order of CMCUST | `core/services/nwc700/application/service.go:51` |

- **Three counts of declared deviations.** The code has 56 `PORT-NOTE` markers. The generation record, and the panel with it, counts 53. The package README lists 55: the same 53 plus `core/services/nwc300/handler/handler.go:61` and `core/services/nwc400/grpc_handlers/program_handler.go:22`. The 56th, `core/services/nwc610/application/service.go:283` ("PORT-NOTE [The printed message does not depend on the print]", written without the colon), is in neither list. Each deviation is explained at its line; one applies to every interactive service: one call is one key press, and the program's working storage travels between calls in a sealed screen state.
- **Claim C8 was not measured.** C8 is the structural shape of the delivered code, from a re-analysis of the frozen tree: services, inter-service edges, cycles and shared `db2access` table declarations. The shared-table part did not run. The signed reason: "not measured: sharedTables (the tree has a go.mod replace, a go.work, a vendor directory or a second go.mod, so the packages the build reads are not only the ones whose source is in the tree)". Here the cause is `vendor/`.
- **Configuration is required before start.** See step 4 of the install.
- **Text inside the package that is not edited here.** Any change would break the manifest match, so these stay as Milton Prism froze them: the Go module is named `milton_prism` (see `go.mod`); comments in `pkg/screenstate` and `pkg/db2access`, the `.env.example` files and the package README cite measurements on a public IBM i test host and refer to internal design documents that are not in the package; the package README suggests `GOTOOLCHAIN=go1.27.4` for an exact patch build, while the certified gates used go1.27.5; and the `nwc400` row of its deviations table has a truncated summary ("[The program is").

## Certificate and verification

Milton Prism certified this package with a signed attestation over `deliverable.zip` and `manifest.json`. The full-plan policy passed. Claims C1 to C7 and C9 were measured; C8 was not (see [Known limits](#known-limits)). The signed attestation itself is not published here, because it carries internal run identifiers. It is available on request.

| File | SHA-256 |
|------|---------|
| `deliverable.zip` | `7a6eabde3d82fc2a5c8a78642db05e749288e4b18030a09272c9be808a134ef2` |
| `manifest.json` | `1d12254d0b71162771bc115c9a60b7fbdc40805af95e2386cff20a6037b988ea` |

From the repository root, with Python 3 and nothing else:

```sh
python3 -I verify.py                # the ZIP against the manifest
python3 -I verify.py northwind-go   # and the unpacked tree too
```

The script prints both hashes and checks them against the values above, then checks every file of the archive (and of the unpacked directory, when given) against its manifest row (size and SHA-256), with no file missing or extra. It prints `OK`; otherwise it prints `FAIL <reason>` (or a Python error for a file it cannot read) and exits 1. The same check by hand: `sha256sum deliverable.zip manifest.json`. These checks prove integrity against the hashes published here, not who produced the files: that is what the signed attestation adds, and it is available on request.

What the claims state:

| Claim | Statement | Status |
|-------|-----------|--------|
| C1 | The ZIP holds exactly the files of `manifest.json`, with those SHA-256 values and origins | measured |
| C2 | The freeze comes from the named generation run, plan digest and analysis digest at the source commit | measured |
| C3 | `go build`, `go vet`, `go test`, `go mod verify` and `govulncheck` exited 0 on these bytes, in the named image, with go1.27.5 | measured |
| C4 | 645 tests passed, 0 failed, 0 skipped | measured |
| C5 | No delivered file matched the secret rule set | measured |
| C6 | 61 dependency components, 0 known vulnerabilities at the OSV store date 2026-12-25 (2 components have no advisory source: their ecosystem, BSR, is not in OSV) | measured |
| C7 | 13 of 13 plan services generated, each covered by the C3 gate | measured |
| C8 | Structural shape of the result, from a re-analysis of the frozen tree | not measured (see Known limits) |
| C9 | The generation provenance the agent reported, with the tokens reported for every run of each service | measured |

The record is issued by Milton Prism about its own output: "it is not a third-party certification, and it does not assert conformity to the migration plan, functional equivalence or fitness for production."

## Related repositories

- Source: [ZodandSons/northwind-ibmi-cobol-legacy-application](https://github.com/ZodandSons/northwind-ibmi-cobol-legacy-application), commit `1b12bbb76c7176247abbe58dfd87da40549767c4`.
- [RustLangLatam/cobolnum-go](https://github.com/RustLangLatam/cobolnum-go): COBOL decimal arithmetic for Go, a dependency of the generated code (v0.1.0).
- [RustLangLatam/i400](https://github.com/RustLangLatam/i400): the IBM i host-server driver the Db2 adapter uses (v0.1.3).
- An earlier release of this repository is archived on Zenodo: [10.5281/zenodo.24591998](https://doi.org/10.5281/zenodo.24591998).

## Licence

This repository is licensed under the GNU General Public License v3.0 (see [`LICENSE`](LICENSE)). The generated code is derived from the Northwind IBM i COBOL application, which is GPL-3.0. The original COBOL programs, DDS sources and copybooks are the work of the upstream author, at the commit named above.
