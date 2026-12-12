FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm
# Repo Yarn bawaan image ini kuncinya kedaluwarsa dan membuat apt-get update gagal.
RUN rm -f /etc/apt/sources.list.d/yarn.list

# Pasang Gitleaks saat build, sebelum postCreateCommand.
RUN set -eu; version=8.18.4; \
    case "$(uname -m)" in \
      x86_64) arch=x64; checksum=ba6dbb656933921c775ee5a2d1c13a91046e7952e9d919f9bac4cec61d628e7d ;; \
      aarch64) arch=arm64; checksum=bf5f7f466ebfade1296c8bd32cf7d3f592c2aa78836aa9980ffbe2cadca7a861 ;; \
      *) echo "Arsitektur Gitleaks tidak didukung: $(uname -m)" >&2; exit 1 ;; \
    esac; \
    archive="$(mktemp)"; \
    trap 'rm -f "$archive"' EXIT; \
    curl --fail --silent --show-error --location --retry 3 \
      "https://github.com/gitleaks/gitleaks/releases/download/v${version}/gitleaks_${version}_linux_${arch}.tar.gz" \
      --output "$archive"; \
    echo "$checksum  $archive" | sha256sum --check; \
    tar -xzf "$archive" -C /usr/local/bin gitleaks; \
    gitleaks version
