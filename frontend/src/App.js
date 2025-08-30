import React, { useState, useEffect, useRef } from "react";
import "./App.css";
import { BrowserRouter, Routes, Route, useNavigate, useParams } from "react-router-dom";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// YouTube Player Component
const YouTubePlayer = ({ videoId, onReady, onStateChange }) => {
  const playerRef = useRef(null);

  useEffect(() => {
    if (!window.YT) {
      const script = document.createElement('script');
      script.src = 'https://www.youtube.com/iframe_api';
      document.body.appendChild(script);
      
      window.onYouTubeIframeAPIReady = () => {
        createPlayer();
      };
    } else {
      createPlayer();
    }

    function createPlayer() {
      if (playerRef.current) {
        const player = new window.YT.Player(playerRef.current, {
          height: '0',
          width: '0',
          videoId: videoId,
          playerVars: {
            autoplay: 0,
            controls: 0,
            disablekb: 1,
            fs: 0,
            modestbranding: 1,
            rel: 0
          },
          events: {
            onReady: onReady,
            onStateChange: onStateChange
          }
        });
      }
    }
  }, [videoId, onReady, onStateChange]);

  return <div ref={playerRef} style={{ display: 'none' }}></div>;
};

// Create Mixtape Component
const CreateMixtape = () => {
  const navigate = useNavigate();
  const [recipientName, setRecipientName] = useState("");
  const [tracks, setTracks] = useState([{ url: "" }]);
  const [loading, setLoading] = useState(false);

  const addTrack = () => {
    if (tracks.length < 5) {
      setTracks([...tracks, { url: "" }]);
    }
  };

  const updateTrack = (index, url) => {
    const newTracks = [...tracks];
    newTracks[index].url = url;
    setTracks(newTracks);
  };

  const removeTrack = (index) => {
    if (tracks.length > 1) {
      setTracks(tracks.filter((_, i) => i !== index));
    }
  };

  const createMixtape = async () => {
    const validTracks = tracks.filter(track => track.url.trim());
    if (validTracks.length === 0) {
      alert("Please add at least one YouTube URL");
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/mixtapes`, {
        recipient_name: recipientName || null,
        tracks: validTracks
      });
      
      navigate(`/mixtape/${response.data.id}`);
    } catch (error) {
      console.error("Error creating mixtape:", error);
      alert("Error creating mixtape. Please check your YouTube URLs.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-pink-100 via-purple-50 to-indigo-100 p-4">
      <div className="max-w-2xl mx-auto pt-8">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">📼 Mixtape Radio</h1>
          <p className="text-gray-600">Create a retro mixtape with your favorite YouTube tracks</p>
        </div>

        <div className="bg-white rounded-2xl shadow-xl p-8 border-4 border-gray-200">
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              For (Optional)
            </label>
            <input
              type="text"
              value={recipientName}
              onChange={(e) => setRecipientName(e.target.value)}
              placeholder="Who is this mixtape for?"
              className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:border-purple-500 focus:outline-none transition-colors"
            />
          </div>

          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-gray-800">Add Tracks (Max 5)</h3>
            {tracks.map((track, index) => (
              <div key={index} className="flex gap-2">
                <input
                  type="text"
                  value={track.url}
                  onChange={(e) => updateTrack(index, e.target.value)}
                  placeholder={`Track ${index + 1} - Paste YouTube URL here`}
                  className="flex-1 px-4 py-3 border-2 border-gray-300 rounded-lg focus:border-purple-500 focus:outline-none transition-colors"
                />
                {tracks.length > 1 && (
                  <button
                    onClick={() => removeTrack(index)}
                    className="px-4 py-3 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors"
                  >
                    ✕
                  </button>
                )}
              </div>
            ))}
          </div>

          <div className="flex gap-4 mt-6">
            {tracks.length < 5 && (
              <button
                onClick={addTrack}
                className="px-6 py-3 bg-gray-500 text-white rounded-lg hover:bg-gray-600 transition-colors"
              >
                + Add Track
              </button>
            )}
            
            <button
              onClick={createMixtape}
              disabled={loading}
              className="flex-1 px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors disabled:opacity-50"
            >
              {loading ? "Creating..." : "🎵 Create Mixtape"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

// Radio Player Component
const RadioPlayer = () => {
  const { id } = useParams();
  const [mixtape, setMixtape] = useState(null);
  const [currentTrack, setCurrentTrack] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [loading, setLoading] = useState(true);
  const [players, setPlayers] = useState([]);
  const [shareUrl, setShareUrl] = useState("");

  useEffect(() => {
    fetchMixtape();
    setShareUrl(window.location.href);
  }, [id]);

  const fetchMixtape = async () => {
    try {
      const response = await axios.get(`${API}/mixtapes/${id}`);
      setMixtape(response.data);
    } catch (error) {
      console.error("Error fetching mixtape:", error);
    } finally {
      setLoading(false);
    }
  };

  const onPlayerReady = (event, index) => {
    const newPlayers = [...players];
    newPlayers[index] = event.target;
    setPlayers(newPlayers);
  };

  const onStateChange = (event, index) => {
    if (event.data === window.YT.PlayerState.ENDED) {
      nextTrack();
    }
  };

  const playTrack = (trackIndex) => {
    if (players[currentTrack]) {
      players[currentTrack].pauseVideo();
    }
    
    setCurrentTrack(trackIndex);
    setIsPlaying(true);
    
    setTimeout(() => {
      if (players[trackIndex]) {
        players[trackIndex].playVideo();
      }
    }, 100);
  };

  const pauseTrack = () => {
    if (players[currentTrack]) {
      players[currentTrack].pauseVideo();
      setIsPlaying(false);
    }
  };

  const stopTrack = () => {
    if (players[currentTrack]) {
      players[currentTrack].stopVideo();
      setIsPlaying(false);
    }
  };

  const nextTrack = () => {
    if (mixtape && currentTrack < mixtape.tracks.length - 1) {
      playTrack(currentTrack + 1);
    } else {
      stopTrack();
    }
  };

  const prevTrack = () => {
    if (currentTrack > 0) {
      playTrack(currentTrack - 1);
    }
  };

  const resetPlaylist = () => {
    stopTrack();
    setCurrentTrack(0);
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(shareUrl);
    alert("Mixtape link copied to clipboard!");
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-pink-100 via-purple-50 to-indigo-100 flex items-center justify-center">
        <div className="text-2xl text-gray-600">Loading mixtape...</div>
      </div>
    );
  }

  if (!mixtape) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-pink-100 via-purple-50 to-indigo-100 flex items-center justify-center">
        <div className="text-center">
          <div className="text-2xl text-gray-600 mb-4">Mixtape not found</div>
          <button
            onClick={() => window.location.href = '/'}
            className="px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
          >
            Create New Mixtape
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-pink-100 via-purple-50 to-indigo-100 p-4">
      <div className="max-w-4xl mx-auto pt-8">
        {/* Hidden YouTube Players */}
        {mixtape.tracks.map((track, index) => (
          <YouTubePlayer
            key={index}
            videoId={track.video_id}
            onReady={(event) => onPlayerReady(event, index)}
            onStateChange={(event) => onStateChange(event, index)}
          />
        ))}

        {/* Radio Interface */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">📻 Mixtape Radio</h1>
          {mixtape.recipient_name && (
            <p className="text-xl text-purple-600">For: {mixtape.recipient_name}</p>
          )}
        </div>

        {/* Retro Radio Design */}
        <div className="bg-gradient-to-b from-gray-800 to-gray-900 rounded-3xl p-8 shadow-2xl border-8 border-gray-600 mx-auto max-w-2xl">
          {/* Radio Screen */}
          <div className="bg-green-900 rounded-lg p-6 mb-6 border-4 border-green-700">
            <div className="text-green-400 font-mono text-center">
              <div className="text-lg mb-2">♪ TRACK {currentTrack + 1} / {mixtape.tracks.length} ♪</div>
              <div className="text-sm text-green-300">
                {isPlaying ? "▶ PLAYING" : "⏸ PAUSED"}
              </div>
            </div>
          </div>

          {/* Track List */}
          <div className="bg-gray-700 rounded-lg p-4 mb-6">
            <h3 className="text-white text-lg font-semibold mb-3 text-center">Playlist</h3>
            <div className="space-y-2 max-h-40 overflow-y-auto">
              {mixtape.tracks.map((track, index) => (
                <div
                  key={index}
                  className={`flex items-center justify-between p-2 rounded cursor-pointer transition-colors ${
                    index === currentTrack
                      ? 'bg-purple-600 text-white'
                      : 'bg-gray-600 text-gray-200 hover:bg-gray-500'
                  }`}
                  onClick={() => playTrack(index)}
                >
                  <span className="text-sm">Track {index + 1}</span>
                  {index === currentTrack && isPlaying && (
                    <span className="text-xs">♪ Playing</span>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Controls */}
          <div className="flex justify-center space-x-4 mb-6">
            <button
              onClick={prevTrack}
              className="bg-gray-600 hover:bg-gray-500 text-white px-4 py-2 rounded-full transition-colors"
            >
              ⏮
            </button>
            <button
              onClick={isPlaying ? pauseTrack : () => playTrack(currentTrack)}
              className="bg-purple-600 hover:bg-purple-500 text-white px-6 py-2 rounded-full text-lg transition-colors"
            >
              {isPlaying ? "⏸" : "▶"}
            </button>
            <button
              onClick={stopTrack}
              className="bg-red-600 hover:bg-red-500 text-white px-4 py-2 rounded-full transition-colors"
            >
              ⏹
            </button>
            <button
              onClick={nextTrack}
              className="bg-gray-600 hover:bg-gray-500 text-white px-4 py-2 rounded-full transition-colors"
            >
              ⏭
            </button>
          </div>

          {/* Additional Controls */}
          <div className="flex justify-center space-x-4">
            <button
              onClick={resetPlaylist}
              className="bg-yellow-600 hover:bg-yellow-500 text-white px-4 py-2 rounded-lg transition-colors"
            >
              🔄 Reset
            </button>
            <button
              onClick={copyToClipboard}
              className="bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 rounded-lg transition-colors"
            >
              📋 Share
            </button>
          </div>
        </div>

        {/* Create New Button */}
        <div className="text-center mt-8">
          <button
            onClick={() => window.location.href = '/'}
            className="px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
          >
            Create New Mixtape
          </button>
        </div>
      </div>
    </div>
  );
};

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<CreateMixtape />} />
          <Route path="/mixtape/:id" element={<RadioPlayer />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;