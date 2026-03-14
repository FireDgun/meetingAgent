"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import api from "@/lib/api";
import Navbar from "@/components/Navbar";
import {
  Box,
  Container,
  Typography,
  Card,
  CardContent,
  Grid,
  Chip,
  Button,
  CircularProgress,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";

interface Meeting {
  id: string;
  title: string;
  status: string;
  platform: string;
  created_at: string;
  duration_seconds: number | null;
}

const statusLabels: Record<string, string> = {
  recording: "מקליט",
  transcribing: "מתמלל",
  processing: "מעבד",
  ready: "מוכן",
  failed: "נכשל",
};

export default function MeetingsPage() {
  const router = useRouter();
  const [meetings, setMeetings] = useState<Meeting[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/api/meetings/")
      .then((r) => setMeetings(r.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <Navbar />
      <Container maxWidth="lg" sx={{ py: 3 }}>
        <Box sx={{ display: "flex", justifyContent: "space-between", mb: 3 }}>
          <Typography variant="h4" fontWeight={700}>
            פגישות
          </Typography>
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={() => router.push("/meetings/new")}
          >
            פגישה חדשה
          </Button>
        </Box>

        {loading ? (
          <Box display="flex" justifyContent="center" mt={5}>
            <CircularProgress />
          </Box>
        ) : meetings.length === 0 ? (
          <Card elevation={1}>
            <CardContent sx={{ textAlign: "center", py: 5 }}>
              <Typography variant="h6" color="text.secondary">
                עדיין אין פגישות
              </Typography>
              <Button
                variant="contained"
                sx={{ mt: 2 }}
                onClick={() => router.push("/meetings/new")}
              >
                שלח בוט לפגישה ראשונה
              </Button>
            </CardContent>
          </Card>
        ) : (
          <Grid container spacing={2}>
            {meetings.map((m) => (
              <Grid item xs={12} md={6} lg={4} key={m.id}>
                <Card
                  elevation={1}
                  sx={{
                    cursor: "pointer",
                    transition: "box-shadow 0.2s",
                    "&:hover": { boxShadow: 4 },
                  }}
                  onClick={() => router.push(`/meetings/${m.id}`)}
                >
                  <CardContent>
                    <Typography fontWeight={600} gutterBottom>
                      {m.title}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {m.platform === "google_meet" ? "Google Meet" : "Zoom"}
                    </Typography>
                    {m.duration_seconds && (
                      <Typography variant="body2" color="text.secondary">
                        {Math.round(m.duration_seconds / 60)} דקות
                      </Typography>
                    )}
                    <Box
                      sx={{
                        display: "flex",
                        justifyContent: "space-between",
                        alignItems: "center",
                        mt: 1,
                      }}
                    >
                      <Chip
                        label={statusLabels[m.status] || m.status}
                        size="small"
                        color={
                          m.status === "ready"
                            ? "success"
                            : m.status === "failed"
                            ? "error"
                            : "default"
                        }
                      />
                      <Typography variant="caption" color="text.secondary">
                        {new Date(m.created_at).toLocaleDateString("he-IL")}
                      </Typography>
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        )}
      </Container>
    </Box>
  );
}
