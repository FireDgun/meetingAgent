"use client";

import { useState, useRef, useEffect } from "react";
import {
  Box,
  Typography,
  Paper,
  IconButton,
  Slider,
  ImageList,
  ImageListItem,
} from "@mui/material";
import PlayArrowIcon from "@mui/icons-material/PlayArrow";
import PauseIcon from "@mui/icons-material/Pause";

interface Screenshot {
  timestamp_sec: number;
  file_path: string;
}

interface MeetingPlayerProps {
  audioUrl?: string;
  transcript: string;
  screenshots: Screenshot[];
}

export default function MeetingPlayer({
  audioUrl,
  transcript,
  screenshots,
}: MeetingPlayerProps) {
  const audioRef = useRef<HTMLAudioElement>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);

  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;

    const updateTime = () => setCurrentTime(audio.currentTime);
    const updateDuration = () => setDuration(audio.duration);
    const onEnded = () => setIsPlaying(false);

    audio.addEventListener("timeupdate", updateTime);
    audio.addEventListener("loadedmetadata", updateDuration);
    audio.addEventListener("ended", onEnded);

    return () => {
      audio.removeEventListener("timeupdate", updateTime);
      audio.removeEventListener("loadedmetadata", updateDuration);
      audio.removeEventListener("ended", onEnded);
    };
  }, []);

  const togglePlay = () => {
    const audio = audioRef.current;
    if (!audio) return;
    if (isPlaying) {
      audio.pause();
    } else {
      audio.play();
    }
    setIsPlaying(!isPlaying);
  };

  const handleSeek = (_: Event, value: number | number[]) => {
    const audio = audioRef.current;
    if (!audio) return;
    const time = value as number;
    audio.currentTime = time;
    setCurrentTime(time);
  };

  const formatTime = (secs: number) => {
    const m = Math.floor(secs / 60);
    const s = Math.floor(secs % 60);
    return `${m}:${s.toString().padStart(2, "0")}`;
  };

  // Find the closest screenshot to current time
  const currentScreenshot = screenshots
    .filter((s) => s.timestamp_sec <= currentTime)
    .pop();

  return (
    <Box>
      {audioUrl && (
        <Paper elevation={1} sx={{ p: 2, mb: 3 }}>
          <audio ref={audioRef} src={audioUrl} preload="metadata" />
          <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
            <IconButton onClick={togglePlay} color="primary">
              {isPlaying ? <PauseIcon /> : <PlayArrowIcon />}
            </IconButton>
            <Typography variant="body2" sx={{ minWidth: 45 }}>
              {formatTime(currentTime)}
            </Typography>
            <Slider
              value={currentTime}
              max={duration || 100}
              onChange={handleSeek}
              sx={{ flex: 1 }}
            />
            <Typography variant="body2" sx={{ minWidth: 45 }}>
              {formatTime(duration)}
            </Typography>
          </Box>
        </Paper>
      )}

      {currentScreenshot && (
        <Paper elevation={1} sx={{ p: 2, mb: 3 }}>
          <Typography variant="subtitle2" gutterBottom>
            צילום מסך ({formatTime(currentScreenshot.timestamp_sec)})
          </Typography>
          <Box
            component="img"
            src={currentScreenshot.file_path}
            alt="screenshot"
            sx={{ width: "100%", borderRadius: 1 }}
          />
        </Paper>
      )}

      <Paper elevation={1} sx={{ p: 3 }}>
        <Typography variant="h6" fontWeight={600} gutterBottom>
          תמלול
        </Typography>
        <Typography
          variant="body1"
          sx={{ whiteSpace: "pre-wrap", lineHeight: 2 }}
        >
          {transcript}
        </Typography>
      </Paper>

      {screenshots.length > 1 && (
        <Box sx={{ mt: 3 }}>
          <Typography variant="h6" fontWeight={600} gutterBottom>
            צילומי מסך
          </Typography>
          <ImageList cols={3} gap={8}>
            {screenshots.map((s, i) => (
              <ImageListItem key={i}>
                <Box
                  component="img"
                  src={s.file_path}
                  alt={`screenshot-${i}`}
                  sx={{ borderRadius: 1, width: "100%" }}
                />
                <Typography variant="caption" textAlign="center">
                  {formatTime(s.timestamp_sec)}
                </Typography>
              </ImageListItem>
            ))}
          </ImageList>
        </Box>
      )}
    </Box>
  );
}
