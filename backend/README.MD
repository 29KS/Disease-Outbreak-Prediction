TERMINAL 1 -- run cmd
cd Disease-Outbreak-Prediction-ml-disease (as per folder structure)
cd backend
.\venv\Scripts\activate
pip install -r ai_extension\requirements-extension.txt
python -m pip install xgboost
python -m uvicorn app.main:app --reload --port 8000

--
TERMINAL 2 -- run cmd
cd Disease-Outbreak-Prediction-ml-disease (as per folder structure)
cd backend
.\venv\Scripts\activate
uvicorn ai_extension.main:app --reload --port 8001

--
TERMINAL 3 -- run cmd
cd Disease-Outbreak-Prediction-ml-disease (as per folder structure)
cd frontend
npm install (if not installed, only to be run once)
npm start 
