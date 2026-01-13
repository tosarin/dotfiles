# コマンドプロンプト設定
PROMPT="%F{blue}rtosa%f:%B%F{blue}%~%f%b$ "

# alias
alias vi='nvim'
alias ls='ls -AFG'
alias ll='ls -hlt'
alias rm='rm -i'
alias mv='mv -i'
alias cp='cp -i'
alias ..='cd ..'
alias history='history -Di'

# zsh-comletions
if type brew &>/dev/null; then
  FPATH=$(brew --prefix)/share/zsh-completions:$FPATH
	source /opt/homebrew/share/zsh-autosuggestions/zsh-autosuggestions.zsh
  autoload -Uz compinit && compinit
fi

# History Settings
setopt share_history # 複数のZshセッション間でコマンド履歴を共有する
HISTSIZE=1000 # シェルセッションで保持できる履歴の数
HISTFILE=~/.zsh_history # コマンド履歴を保存するファイル
SAVEHIST=100000 # 保存する履歴の最大数

# Shell Options
setopt nonomatch # ワイルドカードパターンが一致しない場合、そのまま文字列として扱う
setopt correct # コマンドのスペルミスを検出し、修正を提案

# Completion System
autoload -Uz compinit && compinit # 自動補完機能を有効

# Key Bindings
bindkey '^P' history-beginning-search-backward
bindkey '^N' history-beginning-search-forward

# Version Control System Integration (Gitの情報を表示)
autoload -Uz vcs_info
precmd_vcs_info() { vcs_info }
precmd_functions+=( precmd_vcs_info )
setopt prompt_subst
RPROMPT=\$vcs_info_msg_0_
zstyle ':vcs_info:git:*' formats '[%F{yellow}%b%f]%u%c'
zstyle ':vcs_info:git:*' actionformats '[%b|%a]'
zstyle ':vcs_info:git:*' check-for-changes true
zstyle ':vcs_info:git:*' stagedstr ":%F{green}!%f"
zstyle ':vcs_info:git:*' unstagedstr ":%F{red}+%f"

### MANAGED BY RANCHER DESKTOP START (DO NOT EDIT)
export PATH="/Users/rtosa/.rd/bin:$PATH"
### MANAGED BY RANCHER DESKTOP END (DO NOT EDIT)
export PATH="/opt/homebrew/opt/openjdk@17/bin:$PATH"

# AndroidStudio
export ANDROID_HOME="/Users/rtosa/Library/Android/sdk"
export PATH="${PATH}:${ANDROID_HOME}/platform-tools"
export PATH="${PATH}:${ANDROID_HOME}/emulator" 

# mise
eval "$(mise activate zsh)"

# java
export JAVA_HOME=$(/usr/libexec/java_home -v 17)
export PATH=$JAVA_HOME/bin:$PATH

# VS Code の統合ターミナル内だけ Shell Integration を有効化
if [[ "$TERM_PROGRAM" == "vscode" ]]; then
  source "$(code --locate-shell-integration-path zsh)"
fi
# medjedctl completion
source /Users/rtosa/work/search-fe/credential_manager/zsh/medjedctl.zsh

alias claude-model-switch='bash /Users/rtosa/.claude/model-switch-tools/switch_model.sh'
alias claude-model-toggle='bash /Users/rtosa/.claude/model-switch-tools/toggle_model.sh'

# cc-throttle aliases (npx based)
alias run-throttle="bash /Users/rtosa/.claude/cc-throttle/run_throttle.sh"
alias stop-throttle="bash /Users/rtosa/.claude/cc-throttle/stop_throttle.sh"

# Codex CLI API Key
export OPENAI_CODEX_API_KEY="ck-rtosa-7TmyPo85RdPYvidSyJCAtR5k6Bad"
export PATH="$HOME/.local/bin:$PATH"

# bun completions
[ -s "/Users/rtosa/.bun/_bun" ] && source "/Users/rtosa/.bun/_bun"

# bun
export BUN_INSTALL="$HOME/.bun"
export PATH="$BUN_INSTALL/bin:$PATH"

alias claude-mem='/Users/rtosa/.bun/bin/bun "/Users/rtosa/.claude/plugins/marketplaces/thedotmack/plugin/scripts/worker-service.cjs"'

# bun
export BUN_INSTALL="$HOME/.bun"
export PATH="$BUN_INSTALL/bin:$PATH"

# --- Claude Code AWS Credentials Start ---
# Claude Code AWS認証情報 - 2026/1/8 22:51:38に生成
export AWS_REGION="us-east-1"
export AWS_ACCESS_KEY_ID="test"
export AWS_SECRET_ACCESS_KEY="test"
export AWS_SESSION_TOKEN="ck-rtosa-7TmyPo85RdPYvidSyJCAtR5k6Bad"
# --- Claude Code AWS Credentials End ---
