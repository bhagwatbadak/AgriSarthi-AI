# How AgriSarthi AI works (step by step)

This document follows the data from the moment a user opens the site until a disease result appears on screen.

## 1. Sign-up: linking a farmer to a rover (`signup.html`)

```
Admin (admin.html)                     Farmer (signup.html)
 └─ writes channels/<id>  ──────────►   types Channel ID + device password
    {devicePassword, readKey,            1. getDoc(channels/<id>)  exists?
     writeKey, assignedTo:null}          2. password matches?
                                         3. assignedTo === null ?  (not claimed)
                                         4. createUserWithEmailAndPassword  (Firebase Auth)
                                         5. setDoc(users/<uid>, {channelId,...})
                                         6. updateDoc(channels/<id>, {assignedTo: uid})  ← claims it
```
`await` pauses a function until a network call finishes, so the steps above always run in order.

## 2. Login and dashboard (`login.html` → `dashboard.html`)

1. `signInWithEmailAndPassword` (or Google popup) → Firebase returns a signed-in user and stores a token in the browser.
2. `dashboard.html` registers `onAuthStateChanged`. If no user → redirect to `login.html`.
3. With the user's `uid` it reads `users/<uid>` → gets `channelId`, then `channels/<channelId>` → gets `readKey`.
4. Every 15 s: `fetch("https://api.thingspeak.com/channels/<id>/feeds.json?api_key=<readKey>&results=1")`.
5. The JSON `feeds[0]` has `field1…field6`; `updateUI()` writes them into the page.

`js/auth-helper.js` packages steps 2-3 so other pages (notifications, soil moisture, water level) reuse them.

## 3. Sensors → cloud (outside this repo)

The ESP32 / Raspberry Pi sends readings to ThingSpeak (HTTP) and/or a MQTT broker. `temperature.html` subscribes to the MQTT topic over **WebSocket** (`wss://broker.hivemq.com:8884/mqtt`) because browsers cannot open raw TCP sockets.

## 4. Disease detection (`planthealth.html` → `server.py` → YOLO)

```
Browser                                   Python (server.py)                         YOLOv8 (PyTorch)
-------                                   ------------------                         ----------------
canvas.toBlob() / chosen file
FormData.append('image', blob)
fetch POST /predict  ───────────────────► request.files['image'].read()  (bytes)
                                          np.frombuffer → cv2.imdecode  (pixel array)
                                          model(frame, conf=0.4) ───────────────►  resize to 640×640
                                                                                    backbone: extracts features
                                                                                    head: predicts boxes+classes
                                                                                    NMS: removes duplicate boxes
                                          ◄───────────────────────────────────────  Results (boxes, conf, cls)
                                          build JSON + draw boxes (common.py)
                                          cv2.imencode('.jpg') → base64
◄─────────────────────────────────────── JSON {detections, annotated_image}
banner + list + <img src="data:image/jpeg;base64,...">
```

Key ideas:
* **Why load the model once?** Loading weights takes seconds; one prediction takes milliseconds. `server.py` loads at start-up.
* **Confidence threshold (`conf`)** hides weak guesses. Raise it for fewer false alarms, lower it to catch more.
* **CORS**: the page (port 5500) and the API (port 8000) are different *origins*; `flask-cors` tells the browser the call is allowed.
* **NMS (non-maximum suppression)** keeps only the best of several overlapping boxes for the same leaf.

## 5. Training (`train.py`)

For each epoch and each batch of images: **forward pass** (model guesses) → **loss** (how wrong vs your label files) → **backward pass** (gradients) → **optimizer step** (weights nudged). After each epoch the validation set measures **mAP**. `best.pt` is the epoch with the best validation score; `last.pt` is the final epoch.

Label file format (`labels/train/leaf1.txt`), one line per object, values normalised 0-1:
```
5 0.512 0.430 0.320 0.280      # class_id x_center y_center width height
```

## References
* Ultralytics YOLO docs (train, predict, val, export): https://docs.ultralytics.com/
* Python `argparse`: https://docs.python.org/3/library/argparse.html
* Python `pathlib`: https://docs.python.org/3/library/pathlib.html
* Python `os.chdir`: https://docs.python.org/3/library/os.html
* OpenCV-Python tutorials: https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html
* Flask quickstart: https://flask.palletsprojects.com/en/stable/quickstart/
* Flask-CORS: https://flask-cors.readthedocs.io/
* Firebase Auth (web): https://firebase.google.com/docs/auth/web/start
* Cloud Firestore (web): https://firebase.google.com/docs/firestore/quickstart
* ThingSpeak REST API: https://www.mathworks.com/help/thingspeak/rest-api.html
* MDN `fetch`: https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API
* MDN `getUserMedia`: https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia
* MDN CORS: https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS
