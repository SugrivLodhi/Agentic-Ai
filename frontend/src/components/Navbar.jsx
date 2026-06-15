import React from "react";
import { Link, useLocation } from "react-router-dom";
import { AppBar, Toolbar, Typography, Button, Box, IconButton, Drawer, List, ListItem, ListItemButton, ListItemText } from "@mui/material";
import MenuIcon from "@mui/icons-material/Menu";
import PianoIcon from "@mui/icons-material/Piano";

const navItems = [
  { label: "Home", path: "/" },
  { label: "Catalog", path: "/catalog" },
  { label: "AI Search", path: "/search" },
  { label: "AI Assistant", path: "/chat" },
  { label: "Dashboard", path: "/dashboard" }
];

export default function Navbar() {
  const location = useLocation();
  const [mobileOpen, setMobileOpen] = React.useState(false);

  const handleDrawerToggle = () => {
    setMobileOpen(!mobileOpen);
  };

  const drawer = (
    <Box onClick={handleDrawerToggle} sx={{ textAlign: "center", bgcolor: "#0a0b10", height: "100%", color: "#f5f6fa" }}>
      <Typography variant="h6" sx={{ my: 2, display: "flex", alignItems: "center", justifyContent: "center", gap: 1, fontWeight: 800 }}>
        <PianoIcon sx={{ color: "#00f2fe" }} />
        <span style={{ background: "linear-gradient(135deg, #00f2fe 0%, #4facfe 100%)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>
          ANTIGRAVITY
        </span>
      </Typography>
      <List sx={{ px: 2 }}>
        {navItems.map((item) => (
          <ListItem key={item.label} disablePadding>
            <ListItemButton
              component={Link}
              to={item.path}
              sx={{
                textAlign: "center",
                borderRadius: "8px",
                my: 0.5,
                bgcolor: location.pathname === item.path ? "rgba(79, 172, 254, 0.12)" : "transparent",
                color: location.pathname === item.path ? "#00f2fe" : "#a0aec0",
                "&:hover": { bgcolor: "rgba(255,255,255,0.05)" }
              }}
            >
              <ListItemText primary={item.label} />
            </ListItemButton>
          </ListItem>
        ))}
      </List>
    </Box>
  );

  return (
    <AppBar position="sticky" sx={{ background: "rgba(10, 11, 16, 0.75)", backdropFilter: "blur(20px)", borderBottom: "1px solid rgba(255, 255, 255, 0.08)", boxShadow: "none" }}>
      <Toolbar sx={{ display: "flex", justifyContent: "space-between", px: { xs: 2, md: 4 } }}>
        <Box component={Link} to="/" sx={{ display: "flex", alignItems: "center", gap: 1, textDecoration: "none", color: "inherit" }}>
          <PianoIcon sx={{ color: "#00f2fe", fontSize: 28, filter: "drop-shadow(0 0 8px rgba(0, 242, 254, 0.5))" }} />
          <Typography
            variant="h6"
            noWrap
            sx={{
              fontFamily: "'Outfit', sans-serif",
              fontWeight: 800,
              letterSpacing: ".1rem",
              background: "linear-gradient(135deg, #00f2fe 0%, #4facfe 100%)",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent"
            }}
          >
            ANTIGRAVITY MUSIC
          </Typography>
        </Box>

        <Box sx={{ display: { xs: "none", md: "flex" }, gap: 1.5 }}>
          {navItems.map((item) => (
            <Button
              key={item.label}
              component={Link}
              to={item.path}
              sx={{
                color: location.pathname === item.path ? "#00f2fe" : "#a0aec0",
                fontWeight: location.pathname === item.path ? 700 : 500,
                fontSize: "0.9rem",
                textTransform: "none",
                px: 2,
                borderRadius: "20px",
                position: "relative",
                transition: "all 0.2s ease",
                "&:hover": {
                  color: "#f5f6fa",
                  bgcolor: "rgba(255, 255, 255, 0.04)"
                },
                "&::after": location.pathname === item.path ? {
                  content: '""',
                  position: "absolute",
                  bottom: "4px",
                  left: "50%",
                  transform: "translateX(-50%)",
                  width: "12px",
                  height: "3px",
                  borderRadius: "2px",
                  bgcolor: "#00f2fe",
                  boxShadow: "0 0 6px #00f2fe"
                } : {}
              }}
            >
              {item.label}
            </Button>
          ))}
        </Box>

        <IconButton
          color="inherit"
          aria-label="open drawer"
          edge="start"
          onClick={handleDrawerToggle}
          sx={{ display: { md: "none" }, color: "#a0aec0" }}
        >
          <MenuIcon />
        </IconButton>
      </Toolbar>

      <Drawer
        anchor="right"
        open={mobileOpen}
        onClose={handleDrawerToggle}
        ModalProps={{ keepMounted: true }}
        PaperProps={{ sx: { width: 250, bgcolor: "#0a0b10", borderLeft: "1px solid rgba(255,255,255,0.08)" } }}
      >
        {drawer}
      </Drawer>
    </AppBar>
  );
}
