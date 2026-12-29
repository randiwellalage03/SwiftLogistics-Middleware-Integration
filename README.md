# SwiftLogistics Middleware Prototype

## Run

1. Start RabbitMQ
   docker-compose up -d

2. Install dependencies
   pip install -r requirements.txt

3. Create .env (see below)

4. Run the app
   cd app
   uvicorn main:app --reload --port 8000

Open:
- http://localhost:8000/docs          → API docs & test
- http://localhost:15672              → RabbitMQ (guest/guest)
- http://localhost:8000/static/index.html  → simple client