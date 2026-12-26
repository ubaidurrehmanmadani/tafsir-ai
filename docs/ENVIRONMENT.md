# Local audit on 2026-12-26
macOS Sequoia 15.8.3 (24H241), Intel x86_64 i9-8950HK 2.90 GHz, 6 cores,
12 threads, 32 GiB RAM, 201 GiB available. Intel UHD 630 and Radeon Pro 560X
4 GB report Metal. MPS execution untested. CPU is the default.

The default CLI uses another project's PHP 8.5.12 with no ini loaded.
Composer 2.8.9 uses that binary and prints a deprecation. The two Homebrew
paths both reported PHP 8.4.8. XAMPP uses PHP 8.5.12 with its own ini and pdo_mysql,
mbstring, curl, intl, DOM, fileinfo and openssl. Apache loads libphp.so. Its actual
PHP version was not inferred from CLI. XAMPP also shadows head with an HTTP utility.
Use absolute executables and isolated Composer home. Never edit shell profiles.

Homebrew 7.0.12, Git 2.50.1, Node 24.2.0, npm 11.3.0 (min-release-age warning).
System Python 3.9.6, Homebrew Python 3.12.11, no python3.11 on PATH. Docker and
redis-server absent from PATH. mysql client reports MariaDB 10.4.27. No DB login
or server version check. Provision isolated MySQL 8.4 LTS candidate after revalidation
before Phase 3. Check Node toolchain engines before Vue scaffolding.

XAMPP default HTTP and TLS roots cover this directory. AllowOverride All and
authz_core are configured. Two unrelated virtual hosts report missing document roots.
Leave unrelated hosts unchanged.

## Phase 1 update
Project-local bootstrap uv 0.14.0 installed managed CPython 3.11.18. Binary-only
hash-locked environment includes OpenCV headless 5.1.0.95, NumPy 2.4.6, Pillow 13.0.0,
pypdfium2 5.16.0, FastAPI 0.168.5 and Uvicorn 0.58.0. No torch or MPS probe.
