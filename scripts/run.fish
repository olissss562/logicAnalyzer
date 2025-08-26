#run for fish

konsole -e fish ./scripts/run_logic.fish &

echo starting virtual enviroment
. ./.venv/bin/activate.fish



python measure-PSI.py -h
echo Now run your measuring: 