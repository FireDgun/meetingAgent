"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { isAuthenticated } from "@/lib/auth";
import {
  Box,
  Button,
  Container,
  Typography,
  Stack,
} from "@mui/material";
import SmartToyIcon from "@mui/icons-material/SmartToy";

export default function Home() {
  const router = useRouter();

  useEffect(() => {
    if (isAuthenticated()) {
      router.push("/dashboard");
    }
  }, [router]);

  return (
    <Box
      sx={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        background: "linear-gradient(135deg, #1976d2 0%, #9c27b0 100%)",
      }}
    >
      <Container maxWidth="md">
        <Stack spacing={4} alignItems="center" textAlign="center">
          <SmartToyIcon sx={{ fontSize: 80, color: "white" }} />
          <Typography variant="h2" fontWeight={700} color="white">
            עוזר פגישות AI
          </Typography>
          <Typography variant="h5" color="rgba(255,255,255,0.85)">
            שלחו בוט לפגישה, קבלו תמלול מושלם בעברית עם סיכום ופריטי פעולה
          </Typography>
          <Stack direction="row" spacing={2}>
            <Button
              variant="contained"
              size="large"
              onClick={() => router.push("/register")}
              sx={{
                bgcolor: "white",
                color: "primary.main",
                "&:hover": { bgcolor: "grey.100" },
                px: 4,
                py: 1.5,
              }}
            >
              הרשמה
            </Button>
            <Button
              variant="outlined"
              size="large"
              onClick={() => router.push("/login")}
              sx={{
                borderColor: "white",
                color: "white",
                "&:hover": { borderColor: "grey.300", bgcolor: "rgba(255,255,255,0.1)" },
                px: 4,
                py: 1.5,
              }}
            >
              התחברות
            </Button>
          </Stack>
        </Stack>
      </Container>
    </Box>
  );
}
