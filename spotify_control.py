import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os
import subprocess
import time
import psutil

CLIENT_ID = 'your_spotify_client_id_here'
CLIENT_SECRET = 'your_spotify_client_secret_here'
REDIRECT_URI = 'http://127.0.0.1:8888/callback'
SCOPE = 'user-read-playback-state user-modify-playback-state user-read-currently-playing'

sp_oauth = SpotifyOAuth(client_id=CLIENT_ID,
                        client_secret=CLIENT_SECRET,
                        redirect_uri=REDIRECT_URI,
                        scope=SCOPE)

sp = spotipy.Spotify(auth_manager=sp_oauth)

# Helper to check if Spotify is running
def is_spotify_running():
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] and 'spotify' in proc.info['name'].lower():
            return True
    return False

# Helper to launch Spotify
def launch_spotify():
    try:
        # Default install path for Windows Store version
        subprocess.Popen([os.path.expandvars(r'C:\Users\%USERNAME%\AppData\Roaming\Spotify\Spotify.exe')], shell=True)
    except Exception as e:
        print(f"[DEBUG] Could not launch Spotify: {e}")

def search_songs(query, limit=5):
    print(f"[DEBUG] Searching Spotify for: {query}")
    try:
        results = sp.search(q=query, type='track', limit=limit)
        tracks = results.get('tracks', {}).get('items', [])
        song_list = []
        for idx, track in enumerate(tracks, 1):
            song_list.append({
                'index': idx,
                'name': track['name'],
                'artist': track['artists'][0]['name'],
                'uri': track['uri'],
                'album': track['album']['name']
            })
        print(f"[DEBUG] Found {len(song_list)} songs.")
        return song_list
    except Exception as e:
        print(f"[DEBUG] Exception in search_songs: {e}")
        return []

def play_song_by_uri(uri):
    print(f"[DEBUG] Requested to play song by URI: {uri}")
    try:
        if not is_spotify_running():
            print("[DEBUG] Spotify is not running. Launching Spotify...")
            launch_spotify()
            time.sleep(5)
        devices = sp.devices().get('devices', [])
        if not devices:
            print("[DEBUG] No active Spotify devices found. Please open Spotify on your device.")
            return False
        device_id = devices[0]['id']
        sp.start_playback(device_id=device_id, uris=[uri])
        print(f"[DEBUG] Playing song with URI: {uri}")
        return True
    except Exception as e:
        print(f"[DEBUG] Exception in play_song_by_uri: {e}")
        return False

def play_song(song_name):
    print(f"[DEBUG] Requested to play song: {song_name}")
    try:
        if not is_spotify_running():
            print("[DEBUG] Spotify is not running. Launching Spotify...")
            launch_spotify()
            time.sleep(5)
        results = sp.search(q=song_name, type='track', limit=1)
        tracks = results.get('tracks', {}).get('items', [])
        if not tracks:
            print(f"[DEBUG] No results found for '{song_name}'")
            return False
        track_uri = tracks[0]['uri']
        devices = sp.devices().get('devices', [])
        if not devices:
            print("[DEBUG] No active Spotify devices found. Please open Spotify on your device.")
            return False
        device_id = devices[0]['id']
        sp.start_playback(device_id=device_id, uris=[track_uri])
        print(f"[DEBUG] Playing '{tracks[0]['name']}' by {tracks[0]['artists'][0]['name']} on Spotify.")
        return True
    except Exception as e:
        print(f"[DEBUG] Exception in play_song: {e}")
        return False

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == 'search':
        songs = search_songs(' '.join(sys.argv[2:]))
        for song in songs:
            print(f"{song['index']}. {song['name']} - {song['artist']} (Album: {song['album']}) [{song['uri']}]")
    elif len(sys.argv) > 2 and sys.argv[1] == 'playuri':
        play_song_by_uri(sys.argv[2])
    elif len(sys.argv) > 1:
        play_song(' '.join(sys.argv[1:]))
    else:
        print("Usage: python spotify_control.py <song name> | search <query> | playuri <uri>") 