import React from "react";
import { Link } from "react-router-dom";
import { Card, CardContent, Typography, Box, Chip, Rating, Button } from "@mui/material";
import GuitarIcon from "@mui/icons-material/MusicNote";
import KeyboardIcon from "@mui/icons-material/Piano";
import DrumIcon from "@mui/icons-material/SurroundSound";
import MicIcon from "@mui/icons-material/Mic";
import CableIcon from "@mui/icons-material/SettingsInputHdmi";
import VolumeUpIcon from "@mui/icons-material/VolumeUp";
import StarIcon from "@mui/icons-material/Star";

// Map category groups to gradients and icons
const getCategoryStyling = (category) => {
  const cat = category.toLowerCase();
  if (cat.includes("guitar")) {
    return {
      gradient: "linear-gradient(135deg, #ff6b6b 0%, #ff8e53 100%)",
      icon: <GuitarIcon sx={{ color: "#fff", fontSize: 28 }} />
    };
  } else if (cat.includes("keyboard") || cat.includes("piano") || cat.includes("synthesizer") || cat.includes("midi")) {
    return {
      gradient: "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)",
      icon: <KeyboardIcon sx={{ color: "#fff", fontSize: 28 }} />
    };
  } else if (cat.includes("drum")) {
    return {
      gradient: "linear-gradient(135deg, #b834dc 0%, #ea5c5c 100%)",
      icon: <DrumIcon sx={{ color: "#fff", fontSize: 28 }} />
    };
  } else if (cat.includes("microphone") || cat.includes("audio") || cat.includes("monitor") || cat.includes("headphone") || cat.includes("amp")) {
    return {
      gradient: "linear-gradient(135deg, #30cfd0 0%, #330867 100%)",
      icon: <MicIcon sx={{ color: "#fff", fontSize: 28 }} />
    };
  } else {
    return {
      gradient: "linear-gradient(135deg, #f857a6 0%, #ff5858 100%)",
      icon: <VolumeUpIcon sx={{ color: "#fff", fontSize: 28 }} />
    };
  }
};

export default function ProductCard({ product, score, reason }) {
  const { gradient, icon } = getCategoryStyling(product.category);

  return (
    <Card 
      className="glass-panel card-gradient-hover"
      sx={{ 
        height: "100%", 
        display: "flex", 
        flexDirection: "column", 
        bgcolor: "rgba(255, 255, 255, 0.02)", 
        color: "#f5f6fa",
        borderRadius: "16px",
        overflow: "hidden",
        position: "relative"
      }}
    >
      {/* Category Gradient Header */}
      <Box sx={{ background: gradient, height: "100px", display: "flex", alignItems: "center", justifyContent: "space-between", px: 3 }}>
        <Box sx={{ display: "flex", alignItems: "center", gap: 1.5 }}>
          <Box sx={{ background: "rgba(255,255,255,0.2)", p: 1, borderRadius: "50%", display: "flex" }}>
            {icon}
          </Box>
          <Box>
            <Typography variant="caption" sx={{ color: "rgba(255, 255, 255, 0.85)", textTransform: "uppercase", fontWeight: 700, fontSize: "0.7rem", letterSpacing: "0.5px" }}>
              {product.category}
            </Typography>
            <Typography variant="subtitle2" sx={{ color: "#fff", fontWeight: 700, lineHeight: 1.2 }}>
              {product.brand}
            </Typography>
          </Box>
        </Box>
        <Chip 
          label={product.skill_level} 
          size="small" 
          sx={{ 
            bgcolor: "rgba(255, 255, 255, 0.25)", 
            color: "#fff", 
            fontWeight: 700,
            fontSize: "0.7rem"
          }} 
        />
      </Box>

      <CardContent sx={{ flexGrow: 1, display: "flex", flexDirection: "column", p: 2.5, pb: 1 }}>
        <Typography 
          variant="h6" 
          component="h2" 
          sx={{ 
            fontFamily: "'Outfit', sans-serif", 
            fontWeight: 700, 
            fontSize: "1.15rem", 
            mb: 1,
            lineHeight: 1.3,
            minHeight: "45px",
            display: "-webkit-box",
            WebkitLineClamp: 2,
            WebkitBoxOrient: "vertical",
            overflow: "hidden"
          }}
        >
          {product.name}
        </Typography>

        {/* Rating and Price */}
        <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", mb: 2 }}>
          <Typography variant="h6" sx={{ color: "#00f2fe", fontWeight: 800 }}>
            ₹{product.price.toLocaleString("en-IN")}
          </Typography>
          <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
            <StarIcon sx={{ color: "#ffb400", fontSize: 18 }} />
            <Typography variant="body2" sx={{ fontWeight: 700 }}>
              {product.rating}
            </Typography>
          </Box>
        </Box>

        {/* Genres Chips */}
        <Box sx={{ display: "flex", flexWrap: "wrap", gap: 0.5, mb: 2 }}>
          {product.genres.map((genre) => (
            <Chip 
              key={genre} 
              label={genre} 
              size="small" 
              sx={{ 
                bgcolor: "rgba(255, 255, 255, 0.05)", 
                color: "#a0aec0", 
                fontSize: "0.68rem",
                height: "20px",
                border: "1px solid rgba(255, 255, 255, 0.05)"
              }} 
            />
          ))}
        </Box>

        {/* Recommendation Score Display (If Present) */}
        {score !== undefined && (
          <Box 
            sx={{ 
              mt: "auto", 
              mb: 2, 
              p: 1.5, 
              bgcolor: "rgba(79, 172, 254, 0.08)", 
              border: "1px solid rgba(79, 172, 254, 0.2)",
              borderRadius: "8px"
            }}
          >
            <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", mb: 0.5 }}>
              <Typography variant="caption" sx={{ color: "#4facfe", fontWeight: 700 }}>
                Recommendation Match
              </Typography>
              <Typography variant="body2" sx={{ color: "#00f2fe", fontWeight: 800 }}>
                {Math.round(score * 100)}%
              </Typography>
            </Box>
            <Box sx={{ width: "100%", height: "4px", bgcolor: "rgba(255,255,255,0.1)", borderRadius: "2px", overflow: "hidden" }}>
              <Box sx={{ width: `${score * 100}%`, height: "100%", background: "linear-gradient(90deg, #4facfe, #00f2fe)" }} />
            </Box>
            {reason && (
              <Typography variant="caption" sx={{ display: "block", mt: 1, color: "#a0aec0", fontStyle: "italic", lineHeight: 1.2 }}>
                "{reason}"
              </Typography>
            )}
          </Box>
        )}
      </CardContent>

      {/* Details Button */}
      <Box sx={{ p: 2, pt: 0 }}>
        <Button 
          component={Link}
          to={`/products/${product.id}`}
          variant="outlined" 
          fullWidth
          sx={{
            borderColor: "rgba(255,255,255,0.15)",
            color: "#f5f6fa",
            borderRadius: "8px",
            textTransform: "none",
            fontWeight: 600,
            transition: "all 0.2s",
            "&:hover": {
              borderColor: "#00f2fe",
              bgcolor: "rgba(0, 242, 254, 0.05)",
              color: "#00f2fe"
            }
          }}
        >
          View Specs & Graph Nodes
        </Button>
      </Box>
    </Card>
  );
}
