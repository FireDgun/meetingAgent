"use client";

import { useState, useEffect } from "react";
import api from "@/lib/api";
import Navbar from "@/components/Navbar";
import {
  Box,
  Container,
  Typography,
  Card,
  CardContent,
  Grid,
  Button,
  Chip,
  CircularProgress,
  Alert,
} from "@mui/material";
import CheckIcon from "@mui/icons-material/Check";

interface Subscription {
  plan: string;
  max_concurrent_bots: number;
  status: string;
  current_period_end: string;
}

const plans = [
  {
    id: "free",
    name: "חינמי",
    price: 0,
    bots: 0,
    features: ["צפייה בהיסטוריה", "גישה מוגבלת"],
  },
  {
    id: "basic",
    name: "בסיסי",
    price: 99,
    bots: 1,
    features: ["בוט אחד בו-זמנית", "תמלול AI בעברית", "סיכום אוטומטי"],
  },
  {
    id: "pro",
    name: "מקצועי",
    price: 249,
    bots: 3,
    features: [
      "3 בוטים בו-זמנית",
      "תמלול AI בעברית",
      "סיכום אוטומטי",
      "צילומי מסך",
      "עדיפות גבוהה",
    ],
  },
  {
    id: "enterprise",
    name: "ארגוני",
    price: 799,
    bots: 10,
    features: [
      "10 בוטים בו-זמנית",
      "תמלול AI בעברית",
      "סיכום אוטומטי",
      "צילומי מסך",
      "API גישה",
      "תמיכה מועדפת",
    ],
  },
];

export default function BillingPage() {
  const [subscription, setSubscription] = useState<Subscription | null>(null);
  const [loading, setLoading] = useState(true);
  const [upgrading, setUpgrading] = useState<string | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get("/api/billing/subscription")
      .then((r) => setSubscription(r.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const handleUpgrade = async (planId: string) => {
    setError("");
    setUpgrading(planId);
    try {
      // Get user info for the webhook
      const userRes = await api.get("/api/auth/me");
      const userEmail = userRes.data.email;

      const res = await api.post("/api/billing/create-payment", {
        plan: planId,
        full_name: userRes.data.name,
        phone: "0501234567",
        email: userEmail,
      });
      // In production, redirect to Grow payment page
      // For mock, simulate successful upgrade via webhook
      const formData = new URLSearchParams();
      formData.append("transactionId", `mock-${Date.now()}`);
      formData.append("transactionToken", `token-${Date.now()}`);
      formData.append("payerEmail", userEmail);
      formData.append("cField1", planId);
      await api.post("/api/billing/webhook", formData, {
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
      });
      // Refresh subscription
      const sub = await api.get("/api/billing/subscription");
      setSubscription(sub.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || "שגיאה בשדרוג");
    } finally {
      setUpgrading(null);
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

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <Navbar />
      <Container maxWidth="lg" sx={{ py: 3 }}>
        <Typography variant="h4" fontWeight={700} gutterBottom>
          מנוי וחיוב
        </Typography>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        <Grid container spacing={3}>
          {plans.map((plan) => {
            const isCurrent = subscription?.plan === plan.id;
            return (
              <Grid item xs={12} sm={6} md={3} key={plan.id}>
                <Card
                  elevation={isCurrent ? 4 : 1}
                  sx={{
                    border: isCurrent ? "2px solid" : "none",
                    borderColor: "primary.main",
                    height: "100%",
                    display: "flex",
                    flexDirection: "column",
                  }}
                >
                  <CardContent sx={{ flexGrow: 1, p: 3 }}>
                    <Typography variant="h6" fontWeight={700} gutterBottom>
                      {plan.name}
                    </Typography>
                    {isCurrent && (
                      <Chip
                        label="מנוי נוכחי"
                        color="primary"
                        size="small"
                        sx={{ mb: 1 }}
                      />
                    )}
                    <Typography variant="h4" fontWeight={700} gutterBottom>
                      {plan.price === 0 ? "חינם" : `₪${plan.price}`}
                      {plan.price > 0 && (
                        <Typography
                          component="span"
                          variant="body2"
                          color="text.secondary"
                        >
                          /חודש
                        </Typography>
                      )}
                    </Typography>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      {plan.bots} בוטים בו-זמנית
                    </Typography>
                    <Box sx={{ mt: 2 }}>
                      {plan.features.map((f, i) => (
                        <Box
                          key={i}
                          sx={{ display: "flex", alignItems: "center", gap: 1, mb: 0.5 }}
                        >
                          <CheckIcon fontSize="small" color="primary" />
                          <Typography variant="body2">{f}</Typography>
                        </Box>
                      ))}
                    </Box>
                  </CardContent>
                  <Box sx={{ p: 2, pt: 0 }}>
                    {!isCurrent && plan.id !== "free" && (
                      <Button
                        fullWidth
                        variant={plan.id === "pro" ? "contained" : "outlined"}
                        disabled={upgrading === plan.id}
                        onClick={() => handleUpgrade(plan.id)}
                      >
                        {upgrading === plan.id ? "משדרג..." : "שדרג"}
                      </Button>
                    )}
                  </Box>
                </Card>
              </Grid>
            );
          })}
        </Grid>
      </Container>
    </Box>
  );
}
