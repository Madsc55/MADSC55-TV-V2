#!/usr/bin/env bash
# Only the GitHub-hosted Ubuntu image's existing signed distribution sources.
# Do not wait on unrelated package repositories or permit stale/unsigned indexes.
set -euo pipefail

install_ci_ffmpeg() {
  local sources="$1" install_timeout="$2" attempt refreshed=0
  case "$install_timeout" in
    420s|1200s) ;;
    *) echo "::error::Unsupported FFmpeg install timeout"; return 1 ;;
  esac
  if [[ ! -r "$sources" ]] || grep -Eiq '^[[:space:]]*(Trusted|Allow-Insecure|Allow-Weak|Allow-Downgrade-To-Insecure):[[:space:]]*(yes|true|1)[[:space:]]*$' "$sources"; then
    echo "::error::Expected signed Ubuntu source configuration is unavailable or insecure"
    return 1
  fi
  local -a apt_options=(
    -o "Dir::Etc::sourcelist=$sources"
    -o Dir::Etc::sourceparts=-
    -o Acquire::Languages=none
    -o Acquire::AllowInsecureRepositories=false
    -o Acquire::AllowDowngradeToInsecureRepositories=false
    -o APT::Get::AllowUnauthenticated=false
    -o Acquire::Retries=1
    -o DPkg::Lock::Timeout=30
  )
  # The first index refresh previously timed out on runner mirrors. A single
  # bounded retry is allowed; installation is impossible unless refresh succeeds.
  for attempt in 1 2; do
    if timeout --kill-after=15s 120s sudo apt-get "${apt_options[@]}" \
      -o Acquire::http::Timeout=20 -o Acquire::https::Timeout=20 \
      -o APT::Update::Error-Mode=any update; then
      refreshed=1
      break
    fi
    if [[ "$attempt" == 1 ]]; then
      echo "::warning::Ubuntu package index refresh failed; retrying once"
      sleep 3
    fi
  done
  if [[ "$refreshed" != 1 ]]; then
    echo "::error::Signed Ubuntu package index refresh failed twice"
    return 1
  fi
  timeout --kill-after=15s "$install_timeout" sudo env DEBIAN_FRONTEND=noninteractive apt-get \
    "${apt_options[@]}" -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 \
    install -y --no-install-recommends ffmpeg
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  # The call sites pass only a bounded installation deadline, never a source.
  install_ci_ffmpeg /etc/apt/sources.list.d/ubuntu.sources "${1:-}"
fi
