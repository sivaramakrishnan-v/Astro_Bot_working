from flask import Flask, render_template, request, session, jsonify, redirect, url_for
import os

# App logic split into dedicated modules
from services.validation import (
    validate_date,
    validate_time,
    validate_place,
    validate_float_in_range,
)
from services.places import load_places_xml, lookup_place, suggest_places as suggest_places_svc
from ui.render import render_full_result_html


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-me")

    # Prepare offline places DB path (loaded after helpers are defined)
    xml_path = os.path.join(os.path.dirname(__file__), "data", "LatitudeLongitudes.xml")
    app.config["PLACE_DB"] = []

    @app.route("/")
    def index():
        # Reset conversation stage if not present
        if "stage" not in session:
            session.clear()
            session["stage"] = "dob"
            session["messages"] = [
                {"sender": "bot", "text": "Hi! I can collect your birth details."},
                {"sender": "bot", "text": "What is your date of birth? (YYYY-MM-DD)"},
            ]
        return render_template("chat.html")

    @app.route("/reset", methods=["POST"]) 
    def reset():
        session.clear()
        return jsonify({"ok": True})

    @app.route("/messages", methods=["GET"])
    def messages():
        return jsonify(session.get("messages", []))

    @app.route("/stage", methods=["GET"])  
    def stage():
        return jsonify({"stage": session.get("stage", "dob")})

    @app.route("/suggest_places", methods=["GET"])  
    def suggest_places():
        q = (request.args.get("q") or "").strip()
        if not q:
            return jsonify([])
        suggestions = suggest_places_svc(app.config.get("PLACE_DB", []), q, limit=12)
        return jsonify(suggestions)

    @app.route("/message", methods=["POST"]) 
    def message():
        data = request.get_json(silent=True) or {}
        user_text = (data.get("message") or "").strip()
        if not user_text:
            return jsonify({"error": "Empty message."}), 400

        # Ensure session structures
        if "messages" not in session:
            session["messages"] = []
        if "stage" not in session:
            session["stage"] = "dob"

        # Add user message
        session["messages"].append({"sender": "user", "text": user_text})

        stage = session.get("stage", "dob")

        # Handlers for each stage
        if stage == "dob":
            ok, err = validate_date(user_text)
            if not ok:
                reply = (
                    "Please enter date in YYYY-MM-DD format, e.g., 1990-05-23."
                    if not err else err
                )
                session["messages"].append({"sender": "bot", "text": reply})
                return jsonify({"reply": reply, "done": False})
            session["dob"] = user_text
            session["stage"] = "time"
            reply = "Got it. What is your birth time? (HH:MM, 24h)"
            session["messages"].append({"sender": "bot", "text": reply})
            return jsonify({"reply": reply, "done": False})

        if stage == "time":
            ok, err = validate_time(user_text)
            if not ok:
                reply = (
                    "Please enter time in 24h HH:MM format, e.g., 07:45 or 19:05."
                    if not err else err
                )
                session["messages"].append({"sender": "bot", "text": reply})
                return jsonify({"reply": reply, "done": False})
            session["time"] = user_text
            session["stage"] = "place"
            reply = (
                "Thanks. What is your birth place? (City, Country). "
                "I will try to auto-detect coordinates."
            )
            session["messages"].append({"sender": "bot", "text": reply})
            return jsonify({"reply": reply, "done": False})

        if stage == "place":
            ok, err = validate_place(user_text)
            if not ok:
                reply = err or "Please enter a non-empty place (City, Country)."
                session["messages"].append({"sender": "bot", "text": reply})
                return jsonify({"reply": reply, "done": False})
            session["place"] = user_text

            # Try offline lookup first
            hit = lookup_place(app.config.get("PLACE_DB", []), user_text)
            if hit is not None:
                session["lat"] = hit["lat"]
                session["lon"] = hit["lon"]
                session["place"] = hit.get("name") or session.get("place")

                # If timezone could not be inferred, ask for it
                if hit.get("tz") is None:
                    session["stage"] = "tz"
                    reply = (
                        f"Found coordinates for {session['place']}: "
                        f"lat {session['lat']}, lon {session['lon']}. "
                        "Please provide timezone offset from UTC in hours (e.g., 5.5 for IST)."
                    )
                    session["messages"].append({"sender": "bot", "text": reply})
                    return jsonify({"reply": reply, "done": False})

                # Otherwise, proceed to compute
                session["tz"] = hit.get("tz")
                session["stage"] = "done"

                try:
                    result_html = render_full_result_html(
                        dob=session.get("dob"),
                        tob=session.get("time"),
                        place_name=session.get("place"),
                        lat=session.get("lat"),
                        lon=session.get("lon"),
                        tz=session.get("tz"),
                    )
                except Exception as e:
                    result_html = f"<div class='error'>Could not compute chart: {e}</div>"

                session["messages"].append({"sender": "bot", "text": result_html, "html": True})
                followup = "Type 'reset' to enter another birth detail set."
                session["messages"].append({"sender": "bot", "text": followup})
                return jsonify({"reply_html": result_html, "done": True})

            # Fallback to manual coordinates if not found
            session["stage"] = "lat"
            reply = (
                "Couldn't find the place automatically. Please provide latitude in decimal degrees (South negative), e.g., 9.5105."
            )
            session["messages"].append({"sender": "bot", "text": reply})
            return jsonify({"reply": reply, "done": False})

        if stage == "lat":
            ok, val_or_err = validate_float_in_range(user_text, -90.0, 90.0, "Latitude")
            if not ok:
                reply = val_or_err
                session["messages"].append({"sender": "bot", "text": reply})
                return jsonify({"reply": reply, "done": False})
            session["lat"] = float(user_text)
            session["stage"] = "lon"
            reply = (
                "Thanks. Now longitude in decimal degrees (East positive), e.g., 78.0958."
            )
            session["messages"].append({"sender": "bot", "text": reply})
            return jsonify({"reply": reply, "done": False})

        if stage == "lon":
            ok, val_or_err = validate_float_in_range(user_text, -180.0, 180.0, "Longitude")
            if not ok:
                reply = val_or_err
                session["messages"].append({"sender": "bot", "text": reply})
                return jsonify({"reply": reply, "done": False})
            session["lon"] = float(user_text)
            session["stage"] = "tz"
            reply = (
                "Timezone offset from UTC in hours (e.g., 5.5 for IST)."
            )
            session["messages"].append({"sender": "bot", "text": reply})
            return jsonify({"reply": reply, "done": False})

        if stage == "tz":
            ok, val_or_err = validate_float_in_range(user_text, -14.0, 14.0, "Timezone offset")
            if not ok:
                reply = val_or_err
                session["messages"].append({"sender": "bot", "text": reply})
                return jsonify({"reply": reply, "done": False})
            session["tz"] = float(user_text)
            session["stage"] = "done"

            # Compute chart
            try:
                result_html = render_full_result_html(
                    dob=session.get("dob"),
                    tob=session.get("time"),
                    place_name=session.get("place"),
                    lat=session.get("lat"),
                    lon=session.get("lon"),
                    tz=session.get("tz"),
                )
            except Exception as e:
                result_html = f"<div class='error'>Could not compute chart: {e}</div>"

            session["messages"].append({"sender": "bot", "text": result_html, "html": True})
            followup = "Type 'reset' to enter another birth detail set."
            session["messages"].append({"sender": "bot", "text": followup})
            return jsonify({"reply_html": result_html, "done": True})

        # Allow reset command anytime
        if user_text.lower() in {"reset", "/reset"}:
            session.clear()
            reply = "Conversation reset. What is your date of birth? (YYYY-MM-DD)"
            session["messages"] = [
                {"sender": "bot", "text": reply},
            ]
            session["stage"] = "dob"
            return jsonify({"reply": reply, "done": False})

        # If already done, acknowledge and guide
        if stage == "done":
            reply = "Details already captured. Type 'reset' to start over."
            session["messages"].append({"sender": "bot", "text": reply})
            return jsonify({"reply": reply, "done": True})

        # Fallback
        reply = "Sorry, I didn't understand. Let's start with your date of birth (YYYY-MM-DD)."
        session["stage"] = "dob"
        session["messages"].append({"sender": "bot", "text": reply})
        return jsonify({"reply": reply, "done": False})

    

    

        

    # Load places database once app and helpers exist
    try:
        app.config["PLACE_DB"] = load_places_xml(xml_path)
    except Exception:
        app.config["PLACE_DB"] = []

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)









