"use client";

import {
  AppBar,
  Toolbar,
  Typography,
  Button,
  Box,
  IconButton,
} from "@mui/material";
import SmartToyIcon from "@mui/icons-material/SmartToy";
import LogoutIcon from "@mui/icons-material/Logout";
import { useRouter } from "next/navigation";
import { logout } from "@/lib/auth";

export default function Navbar() {
  const router = useRouter();

  return (
    <AppBar position="static" elevation={1}>
      <Toolbar>
        <IconButton
          color="inherit"
          onClick={() => router.push("/dashboard")}
          sx={{ mr: 1 }}
        >
          <SmartToyIcon />
        </IconButton>
        <Typography
          variant="h6"
          fontWeight={700}
          sx={{ flexGrow: 1, cursor: "pointer" }}
          onClick={() => router.push("/dashboard")}
        >
          עוזר פגישות AI
        </Typography>
        <Box sx={{ display: "flex", gap: 1 }}>
          <Button color="inherit" onClick={() => router.push("/dashboard")}>
            לוח בקרה
          </Button>
          <Button color="inherit" onClick={() => router.push("/meetings")}>
            פגישות
          </Button>
          <Button color="inherit" onClick={() => router.push("/billing")}>
            מנוי
          </Button>
          <IconButton color="inherit" onClick={logout}>
            <LogoutIcon />
          </IconButton>
        </Box>
      </Toolbar>
    </AppBar>
  );
}
