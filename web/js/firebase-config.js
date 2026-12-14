// =====================================================================
// Firebase configuration - ONE place for every page (login, signup, ...)
// =====================================================================
// Before: the same block was copy-pasted into 5 HTML files.
// Now: pages do   import { firebaseConfig } from "./js/firebase-config.js";
//
// Is it safe to publish this on GitHub?
//   A Firebase *web* apiKey only identifies your project; it is NOT a secret.
//   Your data is protected by Firestore Security Rules + Authentication
//   (see docs/SECURITY.md). Also restrict the key to your website domain in
//   Google Cloud Console > APIs & Services > Credentials.
export const firebaseConfig = {
  apiKey: "AIzaSyAtDXm_FhtkHB1aKH6EWTzmDPMgm7K1gpg",
  authDomain: "agrisarthi-55f67.firebaseapp.com",
  projectId: "agrisarthi-55f67",
  storageBucket: "agrisarthi-55f67.firebasestorage.app",
  messagingSenderId: "379420710681",
  appId: "1:379420710681:web:b721911568f22874949788",
  measurementId: "G-PY6SLZDEZT"
};
