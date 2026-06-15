import React, { useState } from "react";
import axios from "axios";
import { Box, Typography, TextField, Button, Grid, Card, CardContent, CircularProgress, Chip } from "@mui/material";
import SearchIcon from "@mui/icons-material/Search";
import AutoAwesomeIcon from "@mui/icons-material/AutoAwesome";
import ProductCard from "../components/ProductCard";

const samplePrompts = [
  "Beginner guitar under 10000 for Bollywood songs",
  "Intermediate keyboard for Indian classical and devotional music",
  "Professional electronic drums for metal music",
  "Violin under 20000 for learning classical folk music",
  "Studio dynamic microphone for rock vocals and home recording"
];

export default function AISearch() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [searched, setSearched] = useState(false);

  const handleSearch = (e) => {
    if (e) e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setError(null);
    setSearched(true);

    axios.post("http://localhost:8000/api/ai/search", { query })
      .then(res => {
        setResults(res.data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setError("AI search pipeline failed. Ensure your backend is running at localhost:8000 and .env contains a valid OpenAI API Key.");
        setLoading(false);
      });
  };

  const handlePromptClick = (prompt) => {
    setQuery(prompt);
    // Submit using prompt string immediately
    setLoading(true);
    setError(null);
    setSearched(true);
    axios.post("http://localhost:8000/api/ai/search", { query: prompt })
      .then(res => {
        setResults(res.data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setError("AI search pipeline failed.");
        setLoading(false);
      });
  };

  return (
    <Box className="page-container animate-fade-in">
      <Box sx={{ textAlign: "center", mb: 6 }}>
        <Box 
          sx={{ 
            display: "inline-flex", 
            alignItems: "center", 
            gap: 1, 
            px: 2, 
            py: 0.8, 
            bgcolor: "rgba(79, 172, 254, 0.08)", 
            border: "1px solid rgba(79, 172, 254, 0.2)",
            borderRadius: "30px",
            mb: 2
          }}
        >
          <AutoAwesomeIcon sx={{ color: "#00f2fe", fontSize: 16 }} />
          <Typography variant="caption" sx={{ color: "#00f2fe", fontWeight: 700, letterSpacing: "1px" }}>
            VECTOR SEARCH + GRAPH FILTER PIPELINE
          </Typography>
        </Box>
        <Typography variant="h3" sx={{ fontFamily: "'Outfit', sans-serif", fontWeight: 800, mb: 1 }}>
          AI Semantic Search
        </Typography>
        <Typography variant="body1" sx={{ color: "var(--text-secondary)", maxWidth: "600px", mx: "auto" }}>
          Describe what you are looking for in natural language. Our pipeline generates search vectors, queries the database, applies graph relevance, and ranks results.
        </Typography>
      </Box>

      {/* Search Bar Form */}
      <Box component="form" onSubmit={handleSearch} sx={{ maxWidth: "700px", mx: "auto", mb: 4 }}>
        <Box sx={{ display: "flex", gap: 1 }}>
          <TextField
            fullWidth
            placeholder="e.g. Intermediate digital piano for classical music and studio use..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            disabled={loading}
            sx={{
              "& .MuiOutlinedInput-root": {
                color: "#f5f6fa",
                borderRadius: "30px",
                paddingLeft: "15px",
                bgcolor: "rgba(255,255,255,0.01)",
                "& fieldset": { borderColor: "rgba(255,255,255,0.1)" },
                "&:hover fieldset": { borderColor: "rgba(255,255,255,0.2)" },
                "&.Mui-focused fieldset": { borderColor: "#00f2fe" }
              }
            }}
          />
          <Button 
            type="submit"
            className="glow-btn"
            variant="contained" 
            disabled={loading}
            sx={{ 
              borderRadius: "30px", 
              px: 4, 
              minWidth: "120px" 
            }}
            startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <SearchIcon />}
          >
            Search
          </Button>
        </Box>
      </Box>

      {/* Sample Prompt Chips */}
      <Box sx={{ maxWidth: "700px", mx: "auto", mb: 6, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 1 }}>
        <Typography variant="body2" sx={{ color: "var(--text-muted)", width: "100%", textAlign: "center", mb: 1, fontWeight: 600 }}>
          Or try these suggestions:
        </Typography>
        {samplePrompts.map((p, idx) => (
          <Chip
            key={idx}
            label={p}
            onClick={() => handlePromptClick(p)}
            disabled={loading}
            sx={{
              bgcolor: "rgba(255, 255, 255, 0.03)",
              color: "var(--text-secondary)",
              border: "1px solid rgba(255, 255, 255, 0.08)",
              cursor: "pointer",
              "&:hover": {
                bgcolor: "rgba(0, 242, 254, 0.05)",
                color: "#00f2fe",
                borderColor: "#00f2fe"
              }
            }}
          />
        ))}
      </Box>

      {error && (
        <Box sx={{ p: 3, mb: 4, bgcolor: "rgba(239, 83, 80, 0.1)", border: "1px solid #ef5350", borderRadius: "8px", color: "#ef5350", maxWidth: "800px", mx: "auto" }}>
          <Typography>{error}</Typography>
        </Box>
      )}

      {/* Results grid */}
      {loading ? (
        <Box sx={{ display: "flex", flexWrap: "wrap", flexDirection: "column", alignItems: "center", justifyContent: "center", py: 8 }}>
          <CircularProgress sx={{ color: "#00f2fe", mb: 2 }} />
          <Typography variant="body2" sx={{ color: "var(--text-secondary)" }}>Analyzing query intent & generating OpenAI embeddings...</Typography>
        </Box>
      ) : searched && results.length === 0 ? (
        <Box className="glass-panel" sx={{ p: 6, textAlign: "center", maxWidth: "800px", mx: "auto" }}>
          <Typography variant="h6" sx={{ color: "var(--text-secondary)" }}>No matching instruments found.</Typography>
          <Typography variant="body2" sx={{ color: "var(--text-muted)", mt: 1 }}>Try relaxing your search terms or adjusting budget filters.</Typography>
        </Box>
      ) : (
        results.length > 0 && (
          <Box sx={{ maxWidth: "1000px", mx: "auto" }}>
            <Typography variant="h5" sx={{ fontWeight: 700, mb: 3, fontFamily: "'Outfit', sans-serif" }}>
              Ranked Recommendations
            </Typography>
            <Grid container spacing={3}>
              {results.map((item, idx) => (
                <Grid item xs={12} sm={6} key={idx}>
                  <ProductCard 
                    product={item.product} 
                    score={item.score}
                    reason={item.reason}
                  />
                </Grid>
              ))}
            </Grid>
          </Box>
        )
      )}
    </Box>
  );
}
