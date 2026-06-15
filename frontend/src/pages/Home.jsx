import React from "react";
import { Link } from "react-router-dom";
import { Box, Typography, Button, Grid, Card, CardContent } from "@mui/material";
import AutoAwesomeIcon from "@mui/icons-material/AutoAwesome";
import SearchIcon from "@mui/icons-material/Search";
import ChatIcon from "@mui/icons-material/Chat";
import BarChartIcon from "@mui/icons-material/BarChart";
import QueueMusicIcon from "@mui/icons-material/QueueMusic";

const features = [
  {
    title: "AI Semantic Search",
    description: "Search instruments using natural language like 'beginner acoustic guitar under 10000 for classic rock'.",
    icon: <SearchIcon sx={{ color: "#00f2fe", fontSize: 40 }} />,
    link: "/search",
    actionText: "Launch Search"
  },
  {
    title: "Conversational AI Chat",
    description: "Chat with Antigravity, our AI expert, to discover gear, explore genres, and get recommendations in real-time.",
    icon: <ChatIcon sx={{ color: "#4facfe", fontSize: 40 }} />,
    link: "/chat",
    actionText: "Start Chatting"
  },
  {
    title: "Preference Dashboard",
    description: "Filter by genre, skill, and budget to compute recommendation graph nodes with popularity metrics.",
    icon: <BarChartIcon sx={{ color: "#8a2be2", fontSize: 40 }} />,
    link: "/dashboard",
    actionText: "Open Dashboard"
  },
  {
    title: "Product Catalog",
    description: "Browse our entire inventory of 52 detailed music instruments and accessories with advanced filters.",
    icon: <QueueMusicIcon sx={{ color: "#00e676", fontSize: 40 }} />,
    link: "/catalog",
    actionText: "Browse Catalog"
  }
];

export default function Home() {
  return (
    <Box className="page-container animate-fade-in" sx={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", py: 8 }}>
      
      {/* Hero Section */}
      <Box sx={{ textAlign: "center", mb: 8, maxWidth: "800px" }}>
        <Box 
          sx={{ 
            display: "inline-flex", 
            alignItems: "center", 
            gap: 1, 
            px: 2, 
            py: 0.8, 
            bgcolor: "rgba(0, 242, 254, 0.08)", 
            border: "1px solid rgba(0, 242, 254, 0.2)",
            borderRadius: "30px",
            mb: 3
          }}
        >
          <AutoAwesomeIcon sx={{ color: "#00f2fe", fontSize: 16 }} />
          <Typography variant="caption" sx={{ color: "#00f2fe", fontWeight: 700, letterSpacing: "1px" }}>
            POWERED BY OPENAI EMBEDDINGS & MOCK GRAPH LAYER
          </Typography>
        </Box>

        <Typography 
          variant="h2" 
          component="h1"
          sx={{ 
            fontFamily: "'Outfit', sans-serif", 
            fontWeight: 800, 
            lineHeight: 1.1, 
            mb: 3, 
            fontSize: { xs: "2.5rem", md: "4rem" }
          }}
        >
          Find Your Perfect Sound <br />
          <span className="glow-text">AI Recommendation System</span>
        </Typography>

        <Typography 
          variant="body1" 
          sx={{ 
            color: "var(--text-secondary)", 
            fontSize: "1.15rem", 
            lineHeight: 1.6,
            maxWidth: "650px",
            mx: "auto"
          }}
        >
          A state-of-the-art instrument recommendation pipeline combining vector semantic searches, 
          graph node connections, and live GPT conversational assistants.
        </Typography>
        
        <Box sx={{ mt: 5, display: "flex", gap: 2, justifyContent: "center" }}>
          <Button 
            component={Link}
            to="/chat"
            className="glow-btn"
            variant="contained" 
            size="large"
            sx={{ px: 4, py: 1.5 }}
          >
            Chat with Assistant
          </Button>
          <Button 
            component={Link}
            to="/search"
            variant="outlined" 
            size="large"
            sx={{ 
              borderColor: "rgba(255, 255, 255, 0.15)",
              color: "#f5f6fa",
              borderRadius: "30px",
              px: 4,
              py: 1.5,
              textTransform: "none",
              fontWeight: 600,
              "&:hover": {
                borderColor: "#00f2fe",
                bgcolor: "rgba(0, 242, 254, 0.05)"
              }
            }}
          >
            Search Gear
          </Button>
        </Box>
      </Box>

      {/* Features Grid */}
      <Grid container spacing={3} sx={{ width: "100%", mt: 2 }}>
        {features.map((feature, idx) => (
          <Grid item xs={12} sm={6} key={idx}>
            <Card 
              className="glass-panel" 
              sx={{ 
                height: "100%", 
                bgcolor: "rgba(255,255,255,0.01)", 
                color: "#f5f6fa",
                borderRadius: "16px",
                display: "flex",
                flexDirection: "column",
                transition: "all 0.3s ease",
                "&:hover": {
                  transform: "translateY(-6px)",
                  bgcolor: "rgba(255,255,255,0.03)"
                }
              }}
            >
              <CardContent sx={{ p: 4, flexGrow: 1, display: "flex", flexDirection: "column" }}>
                <Box sx={{ mb: 2 }}>
                  {feature.icon}
                </Box>
                <Typography 
                  variant="h5" 
                  component="h3" 
                  sx={{ 
                    fontFamily: "'Outfit', sans-serif", 
                    fontWeight: 700, 
                    mb: 1.5 
                  }}
                >
                  {feature.title}
                </Typography>
                <Typography 
                  variant="body2" 
                  sx={{ 
                    color: "var(--text-secondary)", 
                    lineHeight: 1.5,
                    mb: 3
                  }}
                >
                  {feature.description}
                </Typography>
                <Button 
                  component={Link}
                  to={feature.link}
                  variant="text" 
                  sx={{ 
                    mt: "auto", 
                    alignSelf: "flex-start", 
                    color: "#00f2fe", 
                    fontWeight: 700, 
                    textTransform: "none",
                    px: 0,
                    "&:hover": { 
                      color: "#4facfe",
                      bgcolor: "transparent"
                    } 
                  }}
                >
                  {feature.actionText} →
                </Button>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Box>
  );
}
