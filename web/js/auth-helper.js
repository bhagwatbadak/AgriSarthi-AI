// =====================================================================
// auth-helper.js - "who is logged in and which rover do they own?"
// =====================================================================
// Used by notifications.html, soil-moisture.html and water-level.html.
//
// FLOW (this is the same chain dashboard.html uses):
//   1. Firebase Auth tells us the logged-in user (or null)
//   2. Firestore  users/{uid}      -> the user's profile, incl. channelId
//   3. Firestore  channels/{id}    -> that rover's ThingSpeak readKey
//   4. We hand everything to your callback as ONE object.
// If nobody is logged in, the browser is sent to login.html.

import { initializeApp } from "https://www.gstatic.com/firebasejs/10.7.1/firebase-app.js";
import { getAuth, onAuthStateChanged } from "https://www.gstatic.com/firebasejs/10.7.1/firebase-auth.js";
import { getFirestore, doc, getDoc } from "https://www.gstatic.com/firebasejs/10.7.1/firebase-firestore.js";
import { firebaseConfig } from "./firebase-config.js";

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const db = getFirestore(app);

/**
 * @param {(session: {uid, email, name, channelId, readKey, writeKey}) => void} callback
 */
export function getLoggedUserSession(callback) {
  onAuthStateChanged(auth, async (user) => {
    if (!user) {
      window.location.href = "login.html";
      return;
    }
    try {
      const userSnap = await getDoc(doc(db, "users", user.uid));
      const profile = userSnap.exists() ? userSnap.data() : {};
      const channelId = profile.channelId || null;

      let readKey = null, writeKey = null;
      if (channelId) {
        const chSnap = await getDoc(doc(db, "channels", channelId));
        if (chSnap.exists()) {
          readKey = chSnap.data().readKey;
          writeKey = chSnap.data().writeKey;
        }
      }
      callback({ uid: user.uid, email: user.email, name: profile.name || "Farmer",
                 channelId, readKey, writeKey });
    } catch (err) {
      console.error("Could not load user session:", err);
    }
  });
}

/** Fetch the newest ThingSpeak feed entry for a session. Returns the feed object or null. */
export async function fetchLatestFeed(session) {
  if (!session.channelId || !session.readKey) return null;
  const url = `https://api.thingspeak.com/channels/${session.channelId}/feeds.json?api_key=${session.readKey}&results=1`;
  const res = await fetch(url);
  const data = await res.json();
  return data.feeds && data.feeds.length ? data.feeds[0] : null;
}
