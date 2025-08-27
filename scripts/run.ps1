#run for windows
#start venv
echo "stahovani updatu"
git pull

. ./.venv/Scripts/Activate.ps1

echo "kontrola knihoven"
pip install -r .\requirements.txt

echo "ukazka co to umi"
py .\measure-PSI.py -h

echo "Napis py .\measure-PSI.py a seriove cislo"

