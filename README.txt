Flask + MySQL sample app

1. Create and activate a virtual environment.
2. Install dependencies: pip install -r requirements.txt
3. Copy .env.example to .env and update database settings.
4. Create the MySQL database/user (see the EC2 instructions in the chat).
5. Run: python app.py
6. Open http://EC2-PUBLIC-IP:5000

The app creates the messages table automatically when the first page is requested.
Do not expose MySQL port 3306 publicly. Restrict TCP 5000 to your own IP for testing.
For production, use Gunicorn behind Nginx and HTTPS rather than Flask's development server.
