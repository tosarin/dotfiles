# Homebrew and mise provide the development tools and language runtimes.
if (( ! $+commands[brew] )) && [[ -x /opt/homebrew/bin/brew ]]; then
  eval "$(/opt/homebrew/bin/brew shellenv zsh)"
fi
if (( $+commands[mise] )); then
  eval "$(mise activate zsh)"
fi

PROMPT='%F{blue}%n%f:%B%F{blue}%~%f%b$ '
RPROMPT='${vcs_info_msg_0_}'
setopt prompt_subst

alias vi='nvim'
alias ls='ls -AFG'
alias ll='ls -hlt'
alias rm='rm -i'
alias mv='mv -i'
alias cp='cp -i'
alias ..='cd ..'
alias history='history -Di'

HISTFILE=$HOME/.zsh_history
HISTSIZE=1000
SAVEHIST=100000
setopt share_history nonomatch correct
bindkey '^P' history-beginning-search-backward
bindkey '^N' history-beginning-search-forward

# Show the Git branch and staged or unstaged changes in the right prompt.
autoload -Uz add-zsh-hook vcs_info
add-zsh-hook precmd vcs_info
zstyle ':vcs_info:git:*' formats '[%F{yellow}%b%f]%u%c'
zstyle ':vcs_info:git:*' actionformats '[%b|%a]'
zstyle ':vcs_info:git:*' check-for-changes true
zstyle ':vcs_info:git:*' stagedstr ':%F{green}!%f'
zstyle ':vcs_info:git:*' unstagedstr ':%F{red}!%f'

# Load extra completion definitions before initializing completion.
if (( $+commands[brew] )); then
  zsh_brew_prefix=${HOMEBREW_PREFIX:-$(brew --prefix)}
  if [[ -d "$zsh_brew_prefix/opt/zsh-completions/share/zsh-completions" ]]; then
    typeset -U fpath
    fpath=("$zsh_brew_prefix/opt/zsh-completions/share/zsh-completions" "${fpath[@]}")
  fi
fi
autoload -Uz compinit
compinit

if [[ -n ${zsh_brew_prefix:-} && -r "$zsh_brew_prefix/opt/zsh-autosuggestions/share/zsh-autosuggestions/zsh-autosuggestions.zsh" ]]; then
  source "$zsh_brew_prefix/opt/zsh-autosuggestions/share/zsh-autosuggestions/zsh-autosuggestions.zsh"
fi
unset zsh_brew_prefix
