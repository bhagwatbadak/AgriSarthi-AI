# 🌾 AgriSarthi AI

Smart-farm platform: a **web dashboard** for a farm rover (sensors, pump, alerts) plus an
**AI service** that detects crop/leaf diseases with **YOLOv8**.

```
AgriSarthi-AI/
├── README.md
├── LICENSE
├── .gitignore / .gitattributes
├── docs/
│   ├── ARCHITECTURE.md      # how data flows through every part (read this to learn)
│   └── SECURITY.md          # what to fix before going public + Firestore rules
├── ai-service/              # 🐍 Python: train + run the disease model
│   ├── data.yaml            # dataset paths + class names
│   ├── train.py             # trains YOLOv8
│   ├── detect.py            # detect on image / video / webcam (command line)
│   ├── server.py            # Flask API used by the website
│   ├── common.py            # shared drawing code + disease advice text
│   ├── requirements.txt
│   ├── weights/             # put best.pt here (not committed)
│   └── data/                # your labelled images (not committed)
└── web/                     # 🌐 HTML/JS front-end (no build step)
    ├── index.html           # redirects to login
    ├── login.html  signup.html  admin.html
    ├── dashboard.html  notifications.html
    ├── planthealth.html     # uploads a photo to the AI server
    ├── temperature.html  soil-moisture.html  roller.html  water-level.html
    ├── js/                  # firebase-config.js, config.js, auth-helper.js
    ├── images/              # add farm.jpg, dashboard-bg.jpg
    └── legacy/              # old single-page dashboard (reference only)
```

## How the pieces connect

```mermaid
flowchart LR
  ESP[ESP32 / Raspberry Pi sensors] -->|HTTP| TS[(ThingSpeak)]
  ESP -->|MQTT| MQ[(HiveMQ broker)]
  TS --> W[Web dashboard]
  MQ --> W
  W <-->|login, users, channels| FB[(Firebase Auth + Firestore)]
  W -->|photo| AI[Flask server.py + YOLOv8]
  AI -->|JSON + annotated image| W
```

## Quick start

### 1. Run the website
Firebase login only works over `http://localhost` or `https` (not by double-clicking the file).
```bash
cd web
python -m http.server 5500
# open http://localhost:5500
```
In Firebase Console enable **Authentication → Email/Password + Google**, create **Firestore**, and add
`localhost` under *Authentication → Settings → Authorized domains*.

### 2. Run the AI service
```bash
cd ai-service
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# a) put labelled images in data/  (see data.yaml), then train:
python train.py --epochs 100 --imgsz 640 --batch 16
cp runs/train/agrisarthi_crop_disease/weights/best.pt weights/best.pt

# b) test from the command line
python detect.py --source some_leaf.jpg

# c) start the API for the website
python server.py                   # http://127.0.0.1:8000/health
```
Then open **Plant Health** in the dashboard. If your server runs elsewhere, edit `AI_API_URL` in `web/js/config.js`.

### 3. First admin & first rover
1. Create an account, then in Firestore add a document `admins/<your UID>` (any field, e.g. `role: "admin"`). Only these users can open `admin.html`.
2. In `admin.html` click **+**, enter the ThingSpeak Channel ID + keys → a device password is generated.
3. Give the Channel ID + password to the farmer; they use them on `signup.html`.

## Firestore data model

| Collection | Document id | Fields |
|---|---|---|
| `users` | Firebase UID | `name`, `email`, `channelId`, `createdAt` |
| `channels` | ThingSpeak channel id | `channelId`, `devicePassword`, `readKey`, `writeKey`, `assignedTo` (UID or `null`), `registeredAt` |
| `admins` | Firebase UID | any field - existence = admin |

## ThingSpeak field map (`web/js/config.js`)
`field1` temperature · `field2` humidity · `field3` soil moisture · `field4` tank · `field5` pump · `field6` battery · `field7` gas (optional) · `field8` distance (optional)

## Known TODOs
- `description.html` (profile page linked from the dashboard avatar) does not exist yet.
- Soil-moisture field map shows one sensor value on all 25 tiles (simulation).
- Device keys live in Firestore in plain text and `signup.html` verifies the device in the browser - see `docs/SECURITY.md` for the proper fix.
- Public MQTT broker (HiveMQ) in `temperature.html`: anyone can read/publish on a public topic. Use a private broker with a username/password for real deployments.
- Report real FPS / mAP numbers from **your own** runs (`train.py` prints mAP, `detect.py` shows FPS) before quoting them on a resume or README.

## License
MIT - see [LICENSE](LICENSE).
