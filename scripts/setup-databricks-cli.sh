#!/bin/bash
# Databricks AppQuest — Quest 3: Databricks CLI setup (WSL / Ubuntu)
# ------------------------------------------------------------------
# Part of the Databricks Lakebase Starter repo.
# See README.md ("Install the Databricks CLI") for the full story.
# Run this in WSL on your PC:  bash setup-databricks-cli.sh
# It installs Homebrew + the Databricks CLI. The auth and aitools
# steps at the end are interactive, so the script prints them for
# you to run yourself after this finishes.
#
# This script contains NO credentials, tokens, or workspace URLs.
# Never paste a token or host into it.
set -e

echo "== 1. System packages =="
sudo apt-get update
sudo apt-get install -y git curl
git --version
curl --version

echo "== 2. Homebrew (skip if already installed) =="
if ! command -v brew >/dev/null 2>&1; then
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  echo 'eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv bash)"' >> ~/.bashrc
  eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv bash)"
fi

echo "== 3. Databricks CLI =="
brew tap databricks/tap
brew trust databricks/tap
brew install databricks
databricks --version

echo ""
echo "== DONE — now run these yourself (interactive) =="
echo "  databricks auth login        # press Enter for DEFAULT profile, approve in browser (Quest 1 workspace)"
echo "  databricks auth profiles     # check it worked"
echo "  databricks aitools list"
echo "  databricks aitools install   # pick your coding agent, press y"
echo "  databricks aitools list      # screenshot this fullscreen, save as DBX_Q3_yekhaung.png (need 5+ skills)"
echo ""
echo "Then upload DBX_Q3_yekhaung.png to Quest 3 bin 1 and the quiz"
echo "score PDF (DBX_Q3_GSL_yekhaung.pdf) to bin 2, tick the"
echo "acknowledgement and click Submit. Submission is final."
