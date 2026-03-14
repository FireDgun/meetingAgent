"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import api from "@/lib/api";
import {
  Container,
  Grid,
  Card,
  CardContent,
  Typography,
  Button,
  Box,
  Chip,
  CircularProgress,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import VideocamIcon from "@mui/icons-material/Videocam";
import PaymentIcon from "@mui/icons-material/Payment";

interface Subscription {
  plan: string;
  max_concurrent_bots: number;
  status: string;
}

interface Meeting {
  id: string;
  title: string;
  status: string;
  platform: string;
  created_at: string;
}

export default function DashboardPage() {
  const router = useRouter();
  const [subscription, setSubscription] = useState<Subscription | null>(null);
  const [meetings, setMeetings] = useState<Meeting[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get("/api/billing/subscription").then((r) => setSubscription(r.data)),
      api.get("/api/meetings/").then((r) => setMeetings(r.data)),
    ])
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" mt={10}>
        <CircularProgress />
      </Box>
    );
  }

  const planNames: Record<string, string> = {
    free: "חינמי",
    basic: "בסיסי",
    pro: "מקצועי",
    enterprise: "ארגוני",
  };

  return (
    <Container maxWidth="lg">
      <Typography variant="h4" fontWeight={700} gutterBottom>
        לוח בקרה
      </Typography>

      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={4}>
          <Card elevation={2}>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                מנוי נוכחי
              </Typography>
              <Typography variant="h5" fontWeight={700}>
                {planNames[subscription?.plan || "free"]}
              </Typography>
              <Chip
                label={subscription?.status === "active" ? "פעיל" : "לא פעיל"}
                color={subscription?.status === "active" ? "success" : "default"}
                size="small"
                sx={{ mt: 1 }}
              />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card elevation={2}>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                בוטים מקסימליים
              </Typography>
              <Typography variant="h5" fontWeight={700}>
                {subscription?.max_concurrent_bots || 0}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                בו-זמנית
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card elevation={2}>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                סה״כ פגישות
              </Typography>
              <Typography variant="h5" fontWeight={700}>
                {meetings.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Box sx={{ display: "flex", gap: 2, mb: 3 }}>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => router.push("/meetings/new")}
        >
          פגישה חדשה
        </Button>
        <Button
          variant="outlined"
          startIcon={<VideocamIcon />}
          onClick={() => router.push("/meetings")}
        >
          כל הפגישות
        </Button>
        <Button
          variant="outlined"
          startIcon={<PaymentIcon />}
          onClick={() => router.push("/billing")}
        >
          שדרוג מנוי
        </Button>
      </Box>

      {meetings.length > 0 && (
        <>
          <Typography variant="h6" fontWeight={600} gutterBottom>
            פגישות אחרונות
          </Typography>
          <Grid container spacing={2}>
            {meetings.slice(0, 6).map((m) => (
              <Grid item xs={12} md={6} lg={4} key={m.id}>
                <Card
                  elevation={1}
                  sx={{ cursor: "pointer", "&:hover": { elevation: 3 } }}
                  onClick={() => router.push(`/meetings/${m.id}`)}
                >
                  <CardContent>
                    <Typography fontWeight={600}>{m.title}</Typography>
                    <Typography variant="body2" color="text.secondary">
                      {m.platform === "google_meet" ? "Google Meet" : "Zoom"}
                    </Typography>
                    <Box
                      sx={{ display: "flex", justifyContent: "space-between", mt: 1 }}
                    >
                      <Chip
                        label={m.status}
                        size="small"
                        color={m.status === "ready" ? "success" : "default"}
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
        </>
      )}
    </Container>
  );
}
