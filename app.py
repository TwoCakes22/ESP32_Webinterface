from esp32_onboarding import create_app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
