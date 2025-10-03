from app import create_app, db

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=1337, use_reloader=True)
