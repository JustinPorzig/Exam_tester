# Bash-Completion für start.sh der Exam-Suite.
#
# Aktivieren (eine von beiden Varianten):
#   source "<repo>/tools/completion/exam-tester.bash"
#   cp "<repo>/tools/completion/exam-tester.bash" ~/.local/share/bash-completion/  (oder /etc/bash_completion.d/)
#
# Completet die Argumente von start.sh: 1-5 (Exame), 8/reset, verify,
# --list, --help.

_exam_tester_complete() {
    local cur
    cur="${COMP_WORDS[COMP_CWORD]}"
    COMPREPLY=($(compgen -W "1 2 3 4 5 8 reset verify --list --help" -- "$cur"))
    return 0
}

complete -F _exam_tester_complete start.sh
complete -F _exam_tester_complete ./start.sh