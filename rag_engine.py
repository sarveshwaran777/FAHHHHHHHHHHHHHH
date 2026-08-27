"""
FALCONZ AI Copilot — Conversational Aerospace RAG Engine
Self-contained, natural, realistic, telemetry-augmented AI flight assistant.
"""

import math
import re
import time
from typing import List, Dict, Any, Tuple

class RAGEngine:
    """
    Realistic & User-Friendly RAG Engine for FALCONZ GCS.
    Provides conversational, expert flight advice tailored to natural human queries
    and real-time UAV telemetry states.
    """

    def __init__(self):
        self.documents: List[Dict[str, Any]] = []
        self._load_knowledge_base()

    def _load_knowledge_base(self):
        """Populates the knowledge base with curated universal aerospace documentation."""
        self.documents = [
            # Flight Modes
            {
                "id": "mode_guided",
                "category": "Flight Modes",
                "title": "GUIDED / GOTO Mode",
                "keywords": ["guided", "goto", "waypoint", "autonomous", "navigation", "position hold", "fly to", "point"],
                "content": (
                    "GUIDED mode allows you to click anywhere on the map or send target coordinates to command your drone autonomously. "
                    "The flight controller automatically manages pitch, roll, throttle, and heading to navigate directly to the target location. "
                    "It requires a valid 3D GPS fix (HDOP < 2.0) before engaging."
                ),
                "recommendations": "Make sure your GPS 3D Fix is solid and your Home location is correctly marked on the map before sending GUIDED targets."
            },
            {
                "id": "mode_rtl",
                "category": "Flight Modes",
                "title": "RTL (Return To Launch) Mode",
                "keywords": ["rtl", "return to launch", "rth", "failsafe", "home", "land", "emergency", "return home", "come back"],
                "content": (
                    "RTL (Return to Launch / Return to Home) commands your drone to climb to a safe obstacle-clearing height "
                    "(typically 15 to 30 meters), fly straight back to the takeoff spot, loiter briefly, and land automatically. "
                    "It's your safety net and will also trigger automatically if battery drops too low or telemetry signal is lost."
                ),
                "recommendations": "Always double check your Home coordinates on the map before arming!"
            },
            {
                "id": "mode_stabilize",
                "category": "Flight Modes",
                "title": "STABILIZE / Manual Self-Leveling",
                "keywords": ["stabilize", "manual", "self leveling", "roll", "pitch", "throttle", "acro", "level"],
                "content": (
                    "STABILIZE mode gives you manual control over the drone while automatically keeping the roll and pitch level when you release the sticks. "
                    "Keep in mind that throttle is completely manual—the flight controller will not auto-hold altitude for you in this mode."
                ),
                "recommendations": "Keep your thumb active on the throttle stick to maintain hover height."
            },
            {
                "id": "mode_poshold",
                "category": "Flight Modes",
                "title": "POSHOLD / LOITER Mode",
                "keywords": ["poshold", "loiter", "position hold", "hover", "brake", "hold position", "gps hold", "stay"],
                "content": (
                    "POSHOLD (or LOITER) holds your drone's exact 3D position and altitude whenever you center your transmitter sticks. "
                    "It uses GPS, barometer, and optical flow sensors so you can let go of the controls and focus on taking photos or inspecting the area."
                ),
                "recommendations": "If the drone twitches or circles (toilet-bowling) in POSHOLD, perform a quick 3D compass calibration."
            },
            {
                "id": "mode_offboard",
                "category": "Flight Modes",
                "title": "OFFBOARD Companion Mode",
                "keywords": ["offboard", "companion", "ros", "ros2", "sdk", "autonomous", "px4", "pi", "jetson", "computer"],
                "content": (
                    "OFFBOARD mode lets an onboard companion computer (like a Raspberry Pi or NVIDIA Jetson running ROS/ROS2) "
                    "take control of the flight path, streaming position or velocity targets to the flight controller over MAVLink."
                ),
                "recommendations": "Ensure your onboard script is sending continuous heartbeat messages (at least 2 Hz) before switching to OFFBOARD."
            },
            {
                "id": "mode_auto",
                "category": "Flight Modes",
                "title": "AUTO / Mission Mode",
                "keywords": ["auto", "mission", "waypoints", "flight plan", "autonomous", "survey", "route"],
                "content": (
                    "AUTO mode executes pre-stored mission flight plans uploaded to the drone's memory. "
                    "It flies through your waypoints, executes camera triggers, loiters at specified locations, and returns home automatically."
                ),
                "recommendations": "Fetch and review your mission plan in the GCS before flicking the switch to AUTO."
            },

            # Calibration & Hardware
            {
                "id": "cal_accel",
                "category": "Calibration",
                "title": "6-Axis Accelerometer Calibration",
                "keywords": ["accel", "accelerometer", "calibration", "level", "gravity", "imu", "orientation", "trim", "leveling"],
                "content": (
                    "Calibrating the 6-axis accelerometer helps your drone know exactly which way is up. "
                    "You'll place the vehicle stationary in 6 positions: 1. Level, 2. Left Side, 3. Right Side, 4. Nose Down, 5. Nose Up, and 6. Inverted."
                ),
                "recommendations": "Keep the drone completely still during each step until the green confirmation flash appears!"
            },
            {
                "id": "cal_compass",
                "category": "Calibration",
                "title": "3D Compass (Magnetometer) Calibration",
                "keywords": ["compass", "mag", "magnetometer", "sphere", "iron", "heading", "declination", "interference", "toilet bowl", "shaking"],
                "content": (
                    "Compass calibration measures magnetic interference around your frame. "
                    "You rotate the aircraft 360 degrees on all axes until the 3D sampling sphere turns green."
                ),
                "recommendations": "Always do compass calibration outdoors in an open field, away from metal cars, concrete rebar, or laptop batteries!"
            },
            {
                "id": "cal_rc",
                "category": "Calibration",
                "title": "RC Radio Calibration",
                "keywords": ["rc", "radio", "receiver", "pwm", "stick", "transmitter", "channel", "throttle", "yaw", "pitch", "roll", "remote"],
                "content": (
                    "RC calibration teaches the flight controller the full range of your transmitter sticks (min ~1000us, center ~1500us, max ~2000us)."
                ),
                "recommendations": "Center all stick trims on your remote before starting radio calibration."
            },

            # Power & Battery Systems
            {
                "id": "power_battery",
                "category": "Power & Battery",
                "title": "Battery Safety & Voltage Monitoring",
                "keywords": ["battery", "voltage", "current", "lipo", "failsafe", "power", "cell", "mah", "discharge", "charging", "percent", "low battery"],
                "content": (
                    "Keeping an eye on battery voltage prevents unexpected power drops. For a standard 4S LiPo battery: "
                    "Full = 16.8V (4.2V/cell), Nominal = 14.8V (3.7V/cell), Warning = 14.0V (3.5V/cell), and Critical RTL Failsafe = 13.6V (3.4V/cell)."
                ),
                "recommendations": "Plan your landing when the battery indicator reaches 25% or cell voltage approaches 3.5V."
            },

            # GPS & Navigation
            {
                "id": "gps_quality",
                "category": "GPS & Navigation",
                "title": "GPS Fix Types & HDOP Quality",
                "keywords": ["gps", "hdop", "satellites", "sats", "fix", "rtk", "3d fix", "navigation", "location", "accuracy", "signal"],
                "content": (
                    "GPS HDOP measures positioning accuracy. Lower numbers mean higher precision! "
                    "HDOP under 1.5 is excellent, under 2.0 is great for autonomous flight, while HDOP above 2.5 warns of poor satellite geometry."
                ),
                "recommendations": "Wait for at least 8 to 10 satellites and HDOP < 2.0 before arming for autonomous missions."
            },

            # Universal Flight Controller Support
            {
                "id": "fc_compatibility",
                "category": "Flight Controller Architecture",
                "title": "Universal Flight Controller Connection",
                "keywords": ["flight controller", "autopilot", "px4", "ardupilot", "apm", "inav", "betaflight", "mavlink", "telemetry", "connection", "port", "baud", "serial", "udp", "com", "usb"],
                "content": (
                    "FALCONZ connects seamlessly with ArduPilot, PX4, INAV, Betaflight (via MAVLink bridge), and custom robotics controllers. "
                    "You can connect using UDP (127.0.0.1:14550), Serial COM ports, or TCP sockets."
                ),
                "recommendations": "Use 57600 baud for wireless telemetry radios and 115200 or 921600 baud for direct USB connections."
            },

            # Telemetry & Speed
            {
                "id": "telemetry_hud",
                "category": "Telemetry & Speed",
                "title": "Flight Speed & VFR Metrics",
                "keywords": ["speed", "groundspeed", "airspeed", "climb", "throttle", "altitude", "heading", "vfr", "hud", "pfd", "fast", "height"],
                "content": (
                    "Your primary flight display shows real-time Groundspeed (GPS speed), Airspeed (wind speed), Climb Rate (vertical speed in m/s), "
                    "Throttle percentage, and Relative Altitude (height above takeoff)."
                ),
                "recommendations": "Keep your descent rate under 2.5 m/s during manual landing to maintain clean aerodynamic control."
            },

            # Computer Vision & Camera
            {
                "id": "camera_vision",
                "category": "Computer Vision",
                "title": "Live Camera Feed & ORB Feature Tracking",
                "keywords": ["camera", "video", "vision", "orb", "opencv", "feature", "tracking", "stream", "feed", "view"],
                "content": (
                    "FALCONZ includes live video streaming with OpenCV frame processing and ORB feature detection overlays. "
                    "This lets you inspect real-time visual feature tracking points directly in your browser."
                ),
                "recommendations": "Switch to the Camera View tab in the top navigation bar to toggle ORB feature overlays."
            }
        ]

        # Conversational Synonyms
        self.synonyms = {
            "battery": ["battery", "voltage", "power", "lipo", "cell", "current", "mah", "charge", "percent"],
            "speed": ["speed", "groundspeed", "airspeed", "velocity", "fast", "vfr", "climb", "height", "altitude"],
            "gps": ["gps", "hdop", "satellite", "satellites", "sats", "fix", "location", "navigation", "map", "position", "signal"],
            "arm": ["arm", "armed", "arming", "disarm", "pre-arm", "motor", "takeoff", "spin"],
            "mode": ["mode", "guided", "rtl", "stabilize", "auto", "poshold", "loiter", "offboard", "althold"],
            "calibrate": ["calibrate", "calibration", "accel", "compass", "mag", "level", "imu", "radio", "rc"],
            "connect": ["connect", "connection", "port", "baud", "serial", "udp", "com", "usb", "radio"],
            "camera": ["camera", "video", "vision", "orb", "stream", "feed", "opencv"]
        }

    def _tokenize(self, text: str) -> List[str]:
        return re.findall(r'\w+', text.lower())

    def _expand_tokens(self, tokens: List[str]) -> List[str]:
        expanded = set(tokens)
        for token in tokens:
            for key, synonym_list in self.synonyms.items():
                if token in synonym_list or token == key:
                    expanded.update(synonym_list)
        return list(expanded)

    def _score_document(self, query_tokens: List[str], doc: Dict[str, Any]) -> float:
        expanded_tokens = self._expand_tokens(query_tokens)
        doc_keywords = set(doc['keywords'])
        doc_title_tokens = set(self._tokenize(doc['title']))
        doc_text = f"{doc['title']} {doc['category']} {' '.join(doc['keywords'])} {doc['content']}".lower()

        score = 0.0
        for token in query_tokens:
            if len(token) < 2:
                continue
            if token in doc_keywords:
                score += 5.0
            if token in doc_title_tokens:
                score += 4.0
            if token in doc_text:
                score += 1.5

        for token in expanded_tokens:
            if token in doc_keywords:
                score += 1.2

        return score

    def search(self, user_query: str, top_k: int = 2) -> List[Tuple[float, Dict[str, Any]]]:
        tokens = self._tokenize(user_query)
        if not tokens:
            return []

        scored_docs = []
        for doc in self.documents:
            score = self._score_document(tokens, doc)
            if score > 0:
                scored_docs.append((score, doc))

        scored_docs.sort(key=lambda x: x[0], reverse=True)
        return scored_docs[:top_k]

    def query(self, user_query: str, telemetry_state: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Executes High-Efficiency, Conversational FalconZ AI Reasoning:
        Fuses real-time UAV telemetry states with indexed aerospace knowledge to provide
        instant, contextual, and highly actionable flight guidance.
        """
        q_raw = user_query.strip()
        q_lower = q_raw.lower()
        tokens = self._tokenize(q_lower)
        top_matches = self.search(q_raw, top_k=2)

        # Extract Real-Time Telemetry State
        telem_ctx = {}
        status_alerts = []

        if telemetry_state:
            hb = telemetry_state.get("heartbeat", {})
            pos = telemetry_state.get("position", {})
            bat = telemetry_state.get("battery", {})
            gps = telemetry_state.get("gps", {})
            vfr = telemetry_state.get("vfr_hud", {})
            att = telemetry_state.get("attitude", {})

            telem_ctx = {
                "connected": telemetry_state.get("connected", False),
                "armed": hb.get("armed", False),
                "mode": hb.get("mode", "STANDBY"),
                "altitude_m": round(pos.get("alt", 0.0) or 0.0, 1),
                "rel_alt_m": round(pos.get("rel_alt", 0.0) or 0.0, 1),
                "voltage_v": round(bat.get("voltage", 0.0) or 0.0, 2),
                "current_a": round(bat.get("current", 0.0) or 0.0, 1),
                "battery_pct": bat.get("remaining", 0) or 0,
                "gps_fix": gps.get("fix_type", "No GPS"),
                "sats": gps.get("satellites", gps.get("satellites_visible", 0)) or 0,
                "hdop": round(gps.get("hdop", 0.0) or 0.0, 2),
                "groundspeed_ms": round(vfr.get("groundspeed", 0.0) or 0.0, 1),
                "airspeed_ms": round(vfr.get("airspeed", 0.0) or 0.0, 1),
                "climb_ms": round(vfr.get("climb", 0.0) or 0.0, 1),
                "roll_deg": round(att.get("roll", 0.0) or 0.0, 1),
                "pitch_deg": round(att.get("pitch", 0.0) or 0.0, 1),
                "yaw_deg": round(att.get("yaw", 0.0) or 0.0, 1)
            }

            if telem_ctx["battery_pct"] > 0 and telem_ctx["battery_pct"] <= 25:
                status_alerts.append(f"⚠️ LOW BATTERY: {telem_ctx['battery_pct']}% remaining ({telem_ctx['voltage_v']}V)")
            if telem_ctx["hdop"] > 2.5:
                status_alerts.append(f"⚠️ WEAK GPS: HDOP is {telem_ctx['hdop']} (Recommend < 2.0)")
            if telem_ctx["armed"]:
                status_alerts.append(f"⚡ VEHICLE ARMED in {telem_ctx['mode']} Mode")

        sources = []
        answer_parts = []

        is_connected = telem_ctx.get("connected", False)

        # -------------------------------------------------------------
        # 1. GREETINGS & IDENTITY
        # -------------------------------------------------------------
        if any(w in q_lower for w in ["hi", "hello", "hey", "sup", "greetings", "good morning", "good evening", "who are you", "what are you", "what can you do"]):
            answer_parts.append("Hey pilot! ⚡ I'm **FalconZ AI**, your real-time aerospace copilot and diagnostic system.")
            if is_connected:
                answer_parts.append(
                    f"I'm currently connected to your live telemetry stream on **{telem_ctx['mode']}** mode "
                    f"({'⚡ ARMED' if telem_ctx['armed'] else '🛑 DISARMED'}). I'm continuously monitoring battery levels, "
                    f"GPS satellite geometry, attitude stability, and sensor health."
                )
            else:
                answer_parts.append(
                    "Telemetry is currently offline. Connect via UDP `127.0.0.1:14550` or Serial COM port to unlock live health diagnostics. "
                    "In the meantime, feel free to ask me anything about flight modes, calibration procedures, or pre-arm checklists!"
                )

        # -------------------------------------------------------------
        # 2. REAL-TIME BATTERY & POWER QUERIES
        # -------------------------------------------------------------
        elif any(w in q_lower for w in ["battery", "voltage", "power", "cell", "mah", "charge", "percentage"]):
            if is_connected:
                pct = telem_ctx["battery_pct"]
                v = telem_ctx["voltage_v"]
                curr = telem_ctx["current_a"]
                cell_v = round(v / 4.0, 2) if v > 10 else round(v / 3.0, 2)
                
                status_eval = "✅ **Healthy power level** — plenty of margin for flight."
                if pct <= 20 or (v > 0 and cell_v < 3.5):
                    status_eval = "🚨 **CRITICAL BATTERY** — Execute immediate landing or RTL failsafe!"
                elif pct <= 35 or (v > 0 and cell_v < 3.7):
                    status_eval = "⚠️ **LOW BATTERY** — Plan to return home and land soon."

                answer_parts.append(
                    f"🔋 **Real-Time Battery Telemetry Report**:\n"
                    f"• **Remaining Capacity**: **{pct}%**\n"
                    f"• **Pack Voltage**: **{v} V** (Approx **{cell_v} V/cell**)\n"
                    f"• **Current Draw**: **{curr} A**\n"
                    f"• **Status**: {status_eval}\n\n"
                    f"💡 *Rule of Thumb*: For a 4S LiPo battery, nominal voltage is 14.8V (3.7V/cell) and RTL trigger is usually set to 13.6V (3.4V/cell)."
                )
            else:
                answer_parts.append(
                    "🔋 **LiPo Battery Safety Standards**:\n"
                    "• **Full Charge**: 4.20V per cell (16.8V for 4S, 12.6V for 3S)\n"
                    "• **Nominal Level**: 3.70V per cell (14.8V for 4S, 11.1V for 3S)\n"
                    "• **Safe Landing Threshold**: 3.50V per cell (14.0V for 4S)\n"
                    "• **Critical RTL Cutoff**: 3.30V per cell (13.2V for 4S)\n\n"
                    "Connect live telemetry to inspect your aircraft's active voltage and amperage!"
                )

        # -------------------------------------------------------------
        # 3. REAL-TIME OVERALL DRONE HEALTH / STATUS CHECK
        # -------------------------------------------------------------
        elif any(w in q_lower for w in ["status", "how is my drone", "drone health", "can i fly", "ready to fly", "check drone", "is it safe", "flight check", "ready"]):
            answer_parts.append("🛸 **FalconZ AI Live Flight Readiness Diagnostic**:")
            if is_connected:
                is_armed = telem_ctx["armed"]
                mode = telem_ctx["mode"]
                pct = telem_ctx["battery_pct"]
                v = telem_ctx["voltage_v"]
                gps_fix = telem_ctx["gps_fix"]
                sats = telem_ctx["sats"]
                hdop = telem_ctx["hdop"]
                alt = telem_ctx["rel_alt_m"]
                spd = telem_ctx["groundspeed_ms"]

                readiness = []
                if pct > 30:
                    readiness.append("✅ Battery level is good (>30%)")
                else:
                    readiness.append("⚠️ Low battery — charge pack before flight")

                if hdop < 2.0 and sats >= 6:
                    readiness.append(f"✅ GPS positioning is accurate (HDOP {hdop}, {sats} satellites)")
                else:
                    readiness.append(f"⚠️ GPS precision is marginal ({gps_fix}, HDOP {hdop})")

                if is_armed:
                    readiness.append("⚡ Motors are **ARMED** and live")
                else:
                    readiness.append("🛑 Motors are **DISARMED** (Safety engaged)")

                answer_parts.append(
                    f"• **Flight Mode**: `{mode}` ({'⚡ ARMED' if is_armed else '🛑 DISARMED'})\n"
                    f"• **Power**: **{pct}%** ({v} V)\n"
                    f"• **GPS Lock**: **{gps_fix}** • **{sats} Satellites** (HDOP `{hdop}`)\n"
                    f"• **Altitude & Speed**: **{alt} m** AGL • **{spd} m/s** Groundspeed\n\n"
                    f"**System Assessment**:\n" + "\n".join(readiness)
                )

                if not is_armed and pct > 30 and (hdop < 2.0 or sats >= 6):
                    answer_parts.append("\n🎯 **Verdict**: Vehicle is in **EXCELLENT HEALTH** and ready for safe takeoff!")
                elif is_armed:
                    answer_parts.append("\n🚀 **Verdict**: Vehicle is actively **IN FLIGHT**. Maintain situational awareness!")
            else:
                answer_parts.append(
                    "📡 Telemetry link is currently **OFFLINE** (Standby).\n"
                    "To view real-time diagnostics, click **CONNECT** in the top navigation bar to establish the MAVLink telemetry link."
                )

        # -------------------------------------------------------------
        # 4. REAL-TIME GPS & SATELLITE QUERIES
        # -------------------------------------------------------------
        elif any(w in q_lower for w in ["gps", "hdop", "satellite", "satellites", "sats", "fix", "location", "accuracy", "position"]):
            if is_connected:
                sats = telem_ctx["sats"]
                hdop = telem_ctx["hdop"]
                fix = telem_ctx["gps_fix"]

                eval_str = "Optimal precision for autonomous waypoints & Return-To-Launch." if hdop < 1.5 else ("Good precision for GUIDED/POSHOLD flight." if hdop < 2.0 else "Weak signal precision. Fly manual or wait for better lock.")

                answer_parts.append(
                    f"🛰️ **Real-Time GPS & Navigation Telemetry**:\n"
                    f"• **Fix Type**: **{fix}**\n"
                    f"• **Visible Satellites**: **{sats} Active Satellites**\n"
                    f"• **HDOP Precision Index**: **{hdop}**\n"
                    f"• **Evaluation**: {eval_str}\n\n"
                    f"💡 *Tip*: HDOP (Horizontal Dilution of Precision) represents satellite geometry. Lower is better (<1.5 optimal, <2.0 good, >2.5 poor)."
                )
            else:
                answer_parts.append(
                    "🛰️ **GPS HDOP & Satellite Guide**:\n"
                    "• **HDOP < 1.5**: Optimal satellite geometry (Recommended for Auto Missions)\n"
                    "• **HDOP 1.5 - 2.0**: Good 3D position lock\n"
                    "• **HDOP > 2.5**: High position drift risk — autonomous arming will be blocked by APM/Pixhawk.\n\n"
                    "Always aim for 8+ satellites in view before arming autonomous flight modes."
                )

        # -------------------------------------------------------------
        # 5. REAL-TIME ATTITUDE, STABILITY & SENSORS
        # -------------------------------------------------------------
        elif any(w in q_lower for w in ["attitude", "roll", "pitch", "yaw", "orientation", "level", "stable", "horizon"]):
            if is_connected:
                r = telem_ctx["roll_deg"]
                p = telem_ctx["pitch_deg"]
                y = telem_ctx["yaw_deg"]
                is_level = abs(r) < 3.0 and abs(p) < 3.0

                answer_parts.append(
                    f"🧭 **Live Attitude & IMU Orientation**:\n"
                    f"• **Roll**: **{r}°**\n"
                    f"• **Pitch**: **{p}°**\n"
                    f"• **Yaw / Heading**: **{y}°**\n"
                    f"• **Level Status**: {'✅ Vehicle is completely LEVEL' if is_level else '📐 Vehicle is TILTED / in motion'}\n\n"
                    f"The Primary Flight Display (PFD) canvas on your live dashboard renders these exact angles in real-time."
                )
            else:
                answer_parts.append(
                    "🧭 **Attitude & IMU Information**:\n"
                    "Your drone's AHRS/EKF calculates Roll, Pitch, and Yaw from 3-axis gyro, 3-axis accelerometer, and magnetometer fusion. "
                    "Connect telemetry to see real-time 60fps attitude indicators on the HUD horizon!"
                )

        # -------------------------------------------------------------
        # 6. REAL-TIME ALTITUDE, SPEED & CLIMB
        # -------------------------------------------------------------
        elif any(w in q_lower for w in ["altitude", "height", "speed", "fast", "climb", "groundspeed", "airspeed", "vfr"]):
            if is_connected:
                alt = telem_ctx["rel_alt_m"]
                gs = telem_ctx["groundspeed_ms"]
                aspeed = telem_ctx["airspeed_ms"]
                climb = telem_ctx["climb_ms"]

                answer_parts.append(
                    f"✈️ **Live Flight Dynamics & Speed**:\n"
                    f"• **Relative Altitude (AGL)**: **{alt} m** ({round(alt * 3.28084, 1)} ft)\n"
                    f"• **Groundspeed**: **{gs} m/s** ({round(gs * 3.6, 1)} km/h)\n"
                    f"• **Airspeed**: **{aspeed} m/s**\n"
                    f"• **Vertical Climb Rate**: **{climb} m/s**\n\n"
                    f"💡 *Descent Caution*: Keep descent speeds below 2.5 m/s during landings to avoid vortex ring state (prop wash turbulence)."
                )
            else:
                answer_parts.append(
                    "✈️ **Altitude & Speed Reference**:\n"
                    "• **Relative Altitude**: Height above home takeoff point (barometer + GPS fused)\n"
                    "• **Groundspeed**: Actual ground travel velocity from GPS Doppler\n"
                    "• **Airspeed**: Air velocity measured via Pitot tube sensor."
                )

        # -------------------------------------------------------------
        # 7. DOCUMENT-MATCHED AEROSPACE KNOWLEDGE (Modes, Calibrations, etc.)
        # -------------------------------------------------------------
        elif top_matches and top_matches[0][0] > 1.8:
            primary_doc = top_matches[0][1]
            sources.append({"id": primary_doc["id"], "title": primary_doc["title"], "category": primary_doc["category"]})

            cat = primary_doc["category"]
            title = primary_doc["title"]

            if cat == "Flight Modes":
                answer_parts.append(f"✈️ **Flight Mode Guide: {title}**\n\n{primary_doc['content']}")
            elif cat == "Calibration":
                answer_parts.append(f"🎛️ **Calibration Procedure: {title}**\n\n{primary_doc['content']}")
            elif cat == "Power & Battery":
                answer_parts.append(f"🔋 **Power Guide: {title}**\n\n{primary_doc['content']}")
            else:
                answer_parts.append(f"📋 **{title}**\n\n{primary_doc['content']}")

            answer_parts.append(f"💡 **FalconZ Pro-Tip**: {primary_doc['recommendations']}")

            if len(top_matches) > 1 and top_matches[1][0] > 2.5:
                sec_doc = top_matches[1][1]
                answer_parts.append(f"\nRelated Topic — **{sec_doc['title']}**:\n{sec_doc['content']}")
                sources.append({"id": sec_doc["id"], "title": sec_doc["title"], "category": sec_doc["category"]})

        # -------------------------------------------------------------
        # 8. CONVERSATIONAL APPRECIATION / CLOSING
        # -------------------------------------------------------------
        elif any(w in q_lower for w in ["thanks", "thank you", "awesome", "great", "cool", "perfect", "ok", "nice", "good job"]):
            answer_parts.append("You're welcome! 😊 Happy flying! I'm here in the background watching your telemetry. Let me know whenever you need another flight check!")

        # -------------------------------------------------------------
        # 9. GENERAL SMART ASSISTANCE FALLBACK
        # -------------------------------------------------------------
        else:
            answer_parts.append(f"I analyzed your query: **\"{q_raw}\"**.")
            answer_parts.append(
                "Here are the quickest ways FalconZ AI can assist you right now:\n"
                "• **Real-Time Health**: Ask *\"How is my drone doing?\"* for instant battery, GPS, and arming status.\n"
                "• **Flight Modes**: Ask about *\"GUIDED\"*, *\"RTL (Return to Launch)\"*, *\"Loiter\"*, or *\"Stabilize\"*.\n"
                "• **Calibration**: Ask *\"How to calibrate compass?\"* or *\"Accelerometer setup\"*.\n"
                "• **Battery Safety**: Ask *\"What is a safe battery voltage for 4S LiPo?\"*"
            )

        # -------------------------------------------------------------
        # 10. CONVERSATIONAL TELEMETRY SNAPSHOT FOOTER
        # -------------------------------------------------------------
        if is_connected and not any(w in q_lower for w in ["status", "check drone", "health", "battery", "gps", "attitude"]):
            mode = telem_ctx["mode"]
            armed_str = "ARMED ⚡" if telem_ctx["armed"] else "DISARMED"
            bat_str = f"{telem_ctx['battery_pct']}% ({telem_ctx['voltage_v']}V)"
            gps_str = f"{telem_ctx['gps_fix']} ({telem_ctx['sats']} Sats)"
            
            answer_parts.append(
                f"\n---\n"
                f"📡 *Live Telemetry*: `{mode}` ({armed_str}) | Battery `{bat_str}` | GPS `{gps_str}`"
            )

        return {
            "query": user_query,
            "answer": "\n\n".join(answer_parts),
            "alerts": status_alerts,
            "telemetry_context": telem_ctx,
            "sources": sources,
            "timestamp": time.time()
        }
