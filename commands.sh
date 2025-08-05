python --version
python -m venv venv

# Linux/Mac
source venv/bin/activate
# Windows  
.\venv\Scripts\activate 

python.exe -m pip install --upgrade pip

#Instala las dependencias
pip install -r requirements.txt
python app.py

del /s /q *.pyc && rmdir /s /q __pycache__


#Git
git init
git commit -m "first commit"
git commit -m "Primer commit del proyecto"
git branch -M main
git remote add origin https://github.com/Betuna/api-rest-xml.git
git push -u origin main