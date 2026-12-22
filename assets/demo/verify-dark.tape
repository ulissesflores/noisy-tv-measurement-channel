# Records the integrity check and the replication. Run from the repository root: vhs assets/demo/verify-dark.tape
Output assets/demo/verify-dark.gif
Set Shell "bash"
Set FontSize 14
Set Width 1200
Set Height 520
Set Padding 20
Set Theme "Dracula"
Set TypingSpeed 45ms
Env PS1 "$ "
Hide
Type "clear" Enter
Type "set -o pipefail" Enter
Type "clear" Enter
Show
Type "python3 scripts/verify_chain.py" Sleep 500ms Enter
Sleep 3s
Type "python3 run_all.py 2>&1 | grep -E 'INTACT|passed|written'" Sleep 500ms Enter
Sleep 14s
