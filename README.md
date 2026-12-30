# dotfiles

macOS 向けの zsh と Neovim の設定です。Homebrew で CLI と zsh の補完を入れ、mise で Python と Node.js のバージョンを管理します。旧構成は `ly-1` ブランチにあります。

## セットアップ

### 1. 基本ツールを入れる

Xcode Command Line Tools が未導入なら `xcode-select --install` を実行し、[Homebrew](https://brew.sh/) をインストールします。Apple Silicon では `brew` がまだ `PATH` に入っていない場合、現在のシェルで `eval "$(/opt/homebrew/bin/brew shellenv zsh)"` を実行できます。

```zsh
brew install mise neovim ripgrep zsh-completions zsh-autosuggestions
mise use --global python@3.15 node@26
```

### 2. 設定をリンクする

```zsh
git clone https://github.com/tosarin/dotfiles.git "$HOME/dotfiles"
mkdir -p "$HOME/.config"
```

クローン済みなら `git clone` は省略します。下のコマンドは、リンク先に既存の設定やシンボリックリンクがある場合にその項目をスキップします。置き換えたい場合は既存の設定を退避してから再実行してください。

```zsh
if [[ ! -e "$HOME/.zshrc" && ! -L "$HOME/.zshrc" ]]; then
  ln -s "$HOME/dotfiles/.zshrc" "$HOME/.zshrc"
fi
if [[ ! -e "$HOME/.config/nvim" && ! -L "$HOME/.config/nvim" ]]; then
  ln -s "$HOME/dotfiles/nvim" "$HOME/.config/nvim"
fi
exec zsh -l
```

### 3. Neovim 専用の Python 環境を作る

Neovim の Python provider は、mise の Python 3.13 から作った専用の仮想環境を参照します。普段使う Python やプロジェクトの依存関係は、この仮想環境とは別に管理します。

```zsh
mkdir -p "$HOME/.local/share/nvim"
mise exec python@3.13 -- python -m venv "$HOME/.local/share/nvim/python-provider-mise"
"$HOME/.local/share/nvim/python-provider-mise/bin/python" -m pip install pynvim
```

### 4. 動作を確認する

`nvim` を起動し、初回は `lazy.nvim` のプラグイン導入が完了するまで待ちます。Neovim 内で以下を確認してください。

- `:checkhealth coc` と `:CocInfo` で CoC の起動を確認する。
- `:checkhealth vim.provider` で Python 3 provider の状態を確認する。
- `:CocList extensions` で、使う言語に必要な拡張を確認する。
- GitHub Copilot を使う場合は `:Copilot setup` で認証し、`:Copilot status` で確認する。

ターミナルからは、プロジェクトのルートで `rg '検索語'` を実行して全文検索を確認できます。

## その他の設定

- `vim/.vimrc` はプラグインを使わない Vim の設定です。
- `coc/`、`karabiner/`、`obsidian/` の設定は、必要に応じて個別に適用できます。
- macOS 固有のパスや認証情報は、各ツールやマシンのローカル設定で管理します。
