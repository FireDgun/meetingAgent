"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import api from "@/lib/api";
import Navbar from "@/components/Navbar";
import {
  Box,
  Container,
  Typography,
  Card,
  CardContent,
  TextField,
  Button,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Alert,
} from "@mui/material";
import RocketLaunchIcon from "@mui/icons-material/RocketLaunch";

export default function NewMeetingPage() {
  const router = useRouter();
  const [meetingUrl, setMeetingUrl] = useState("");
  const [platform, setPlatform] = useState("google_meet");
  const [title, setTitle] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleLaunch = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await api.post("/api/meetings/launch", {
        meeting_url: meetingUrl,
        platform,
        title,
      });
      router.push(`/meetings/${res.data.meeting_id}`);
    } catch (err: any) {
      setError(
        err.response?.data?.detail || "שגיאה בהפעלת הבוט"
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <Navbar />
      <Container maxWidth="sm" sx={{ py: 4 }}>
        <Typography variant="h4" fontWeight={700} gutterBottom>
          שליחת בוט לפגישה
        </Typography>

        <Card elevation={2}>
          <CardContent sx={{ p: 3 }}>
            {error && (
              <Alert severity="error" sx={{ mb: 2 }}>
                {error}
              </Alert>
            )}
            <Box component="form" onSubmit={handleLaunch}>
              <TextField
                fullWidth
                label="כותרת הפגישה (אופציונלי)"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                margin="normal"
              />
              <TextField
                fullWidth
                label="קישור לפגישה"
                placeholder="https://meet.google.com/abc-defg-hij"
                value={meetingUrl}
                onChange={(e) => setMeetingUrl(e.target.value)}
                margin="normal"
                required
                dir="ltr"
              />
              <FormControl fullWidth margin="normal">
                <InputLabel>פלטפורמה</InputLabel>
                <Select
                  value={platform}
                  label="פלטפורמה"
                  onChange={(e) => setPlatform(e.target.value)}
                >
                  <MenuItem value="google_meet">Google Meet</MenuItem>
                  <MenuItem value="zoom">Zoom</MenuItem>
                </Select>
              </FormControl>
              <Button
                type="submit"
                fullWidth
                variant="contained"
                size="large"
                disabled={loading || !meetingUrl}
                startIcon={<RocketLaunchIcon />}
                sx={{ mt: 3 }}
              >
                {loading ? "מפעיל בוט..." : "הפעל בוט"}
              </Button>
            </Box>
          </CardContent>
        </Card>
      </Container>
    </Box>
  );
}
