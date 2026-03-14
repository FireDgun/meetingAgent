"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import api from "@/lib/api";
import Navbar from "@/components/Navbar";
import MeetingPlayer from "@/components/MeetingPlayer";
import {
  Box,
  Container,
  Typography,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Button,
  Grid,
  Paper,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import LightbulbIcon from "@mui/icons-material/Lightbulb";

interface Meeting {
  id: string;
  title: string;
  meeting_url: string;
  platform: string;
  status: string;
  audio_file_path: string | null;
  duration_seconds: number | null;
  screenshots: { timestamp_sec: number; file_path: string }[];
  raw_transcript: string | null;
  processed_result: {
    refined_transcript: string;
    executive_summary: string;
    action_items: string[];
    key_decisions: string[];
  } | null;
  created_at: string;
}

const statusLabels: Record<string, string> = {
  recording: "מקליט",
  transcribing: "מתמלל",
  processing: "מעבד",
  ready: "מוכן",
  failed: "נכשל",
};

export default function MeetingDetailPage() {
  const params = useParams();
  const router = useRouter();
  const [meeting, setMeeting] = useState<Meeting | null>(null);
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState(false);

  useEffect(() => {
    if (params.id) {
      api
        .get(`/api/meetings/${params.id}`)
        .then((r) => setMeeting(r.data))
        .catch(console.error)
        .finally(() => setLoading(false));
    }
  }, [params.id]);

  const handleProcess = async () => {
    if (!meeting) return;
    setProcessing(true);
    try {
      await api.post("/api/ai/process", {
        meeting_id: meeting.id,
        raw_transcript: meeting.raw_transcript || "שלום לכולם, נדון היום ב-API החדש. יש bugs שצריך לתקן לפני ה-sprint.",
      });
      const r = await api.get(`/api/meetings/${meeting.id}`);
      setMeeting(r.data);
    } catch (err) {
      console.error(err);
    } finally {
      setProcessing(false);
    }
  };

  if (loading) {
    return (
      <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
        <Navbar />
        <Box display="flex" justifyContent="center" mt={10}>
          <CircularProgress />
        </Box>
      </Box>
    );
  }

  if (!meeting) {
    return (
      <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
        <Navbar />
        <Container sx={{ py: 4 }}>
          <Typography>פגישה לא נמצאה</Typography>
        </Container>
      </Box>
    );
  }

  const result = meeting.processed_result;

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <Navbar />
      <Container maxWidth="lg" sx={{ py: 3 }}>
        <Button
          startIcon={<ArrowBackIcon />}
          onClick={() => router.push("/meetings")}
          sx={{ mb: 2 }}
        >
          חזרה לפגישות
        </Button>

        <Box sx={{ display: "flex", alignItems: "center", gap: 2, mb: 3 }}>
          <Typography variant="h4" fontWeight={700}>
            {meeting.title}
          </Typography>
          <Chip
            label={statusLabels[meeting.status] || meeting.status}
            color={
              meeting.status === "ready"
                ? "success"
                : meeting.status === "failed"
                ? "error"
                : "default"
            }
          />
        </Box>

        {!result && meeting.status !== "ready" && (
          <Card elevation={2} sx={{ mb: 3 }}>
            <CardContent sx={{ textAlign: "center", py: 4 }}>
              <Typography variant="h6" gutterBottom>
                {meeting.status === "recording"
                  ? "הבוט מקליט את הפגישה..."
                  : "ניתן לעבד את התמלול"}
              </Typography>
              <Button
                variant="contained"
                onClick={handleProcess}
                disabled={processing}
                sx={{ mt: 2 }}
              >
                {processing ? "מעבד..." : "עבד תמלול (דמו)"}
              </Button>
            </CardContent>
          </Card>
        )}

        {result && (
          <Grid container spacing={3}>
            <Grid item xs={12} md={8}>
              <MeetingPlayer
                audioUrl={meeting.audio_file_path || undefined}
                transcript={result.refined_transcript}
                screenshots={meeting.screenshots}
              />
            </Grid>
            <Grid item xs={12} md={4}>
              <Paper elevation={1} sx={{ p: 3, mb: 3 }}>
                <Typography variant="h6" fontWeight={600} gutterBottom>
                  סיכום מנהלים
                </Typography>
                <Typography variant="body1" sx={{ lineHeight: 1.8 }}>
                  {result.executive_summary}
                </Typography>
              </Paper>

              {result.action_items.length > 0 && (
                <Paper elevation={1} sx={{ p: 3, mb: 3 }}>
                  <Typography variant="h6" fontWeight={600} gutterBottom>
                    פריטי פעולה
                  </Typography>
                  <List dense>
                    {result.action_items.map((item, i) => (
                      <ListItem key={i}>
                        <ListItemIcon sx={{ minWidth: 36 }}>
                          <CheckCircleIcon color="primary" fontSize="small" />
                        </ListItemIcon>
                        <ListItemText primary={item} />
                      </ListItem>
                    ))}
                  </List>
                </Paper>
              )}

              {result.key_decisions.length > 0 && (
                <Paper elevation={1} sx={{ p: 3 }}>
                  <Typography variant="h6" fontWeight={600} gutterBottom>
                    החלטות מרכזיות
                  </Typography>
                  <List dense>
                    {result.key_decisions.map((item, i) => (
                      <ListItem key={i}>
                        <ListItemIcon sx={{ minWidth: 36 }}>
                          <LightbulbIcon color="secondary" fontSize="small" />
                        </ListItemIcon>
                        <ListItemText primary={item} />
                      </ListItem>
                    ))}
                  </List>
                </Paper>
              )}
            </Grid>
          </Grid>
        )}
      </Container>
    </Box>
  );
}
