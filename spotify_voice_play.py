import sys
import time
import spotify_control

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python spotify_voice_play.py <song name>")
        sys.exit(1)
    song_name = ' '.join(sys.argv[1:])
    print(f"[DEBUG] Searching and playing top result for: {song_name}")
    songs = spotify_control.search_songs(song_name, limit=1)
    if not songs:
        print(f"No songs found for '{song_name}'")
        sys.exit(2)
    top_song = songs[0]
    result = spotify_control.play_song_by_uri(top_song['uri'])
    if result:
        print(f"Playing '{top_song['name']}' by {top_song['artist']} on Spotify.")
    else:
        print(f"Could not play '{top_song['name']}' by {top_song['artist']}'. Make sure Spotify is open and you have an active device.") 