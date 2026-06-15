import React, { useState, useEffect } from "react";
import { useParams, Link } from "react-router-dom";
import axios from "axios";
import { Box, Grid, Typography, Button, Chip, Rating, CircularProgress, Divider, Paper } from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import StarIcon from "@mui/icons-material/Star";
import AutoAwesomeIcon from "@mui/icons-material/AutoAwesome";
import AccountTreeIcon from "@mui/icons-material/AccountTree";
import ShoppingBagIcon from "@mui/icons-material/ShoppingBag";
import ProductCard from "../components/ProductCard";

export default function ProductDetails() {
  const { id } = useParams();
  const [product, setProduct] = useState(null);
  const [related, setRelated] = useState([]);
  const [accessories, setAccessories] = useState([]);
  const [summary, setSummary] = useState("");
  const [loading, setLoading] = useState(true);
  const [loadingSummary, setLoadingSummary] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    setLoading(true);
    setLoadingSummary(true);
    setError(null);
    setSummary("");

    // Fetch primary product specs
    axios.get(`http://localhost:8000/api/products/${id}`)
      .then(res => {
        setProduct(res.data);
        setLoading(false);
        
        // Parallel requests for related products and accessories from Mock Graph
        axios.get(`http://localhost:8000/api/products/${id}/related`)
          .then(r => setRelated(r.data))
          .catch(e => console.error("Error fetching related products", e));
          
        axios.get(`http://localhost:8000/api/products/${id}/accessories`)
          .then(a => setAccessories(a.data))
          .catch(e => console.error("Error fetching accessories", e));

        // Fetch AI Product Summary
        axios.get(`http://localhost:8000/api/products/${id}/summary`)
          .then(s => {
            setSummary(s.data.summary);
            setLoadingSummary(false);
          })
          .catch(e => {
            console.error("Error fetching AI summary", e);
            setLoadingSummary(false);
          });
      })
      .catch(err => {
        console.error(err);
        setError("Product not found or connection lost.");
        setLoading(false);
      });
  }, [id]);

  if (loading) {
    return (
      <Box sx={{ display: "flex", justifyContent: "center", py: 12 }}>
        <CircularProgress sx={{ color: "#00f2fe" }} />
      </Box>
    );
  }

  if (error || !product) {
    return (
      <Box className="page-container" sx={{ py: 8, textAlign: "center" }}>
        <Typography variant="h5" sx={{ color: "#ef5350", mb: 2 }}>{error || "Product not found"}</Typography>
        <Button component={Link} to="/catalog" startIcon={<ArrowBackIcon />} sx={{ color: "#00f2fe", fontWeight: 700 }}>
          Back to Catalog
        </Button>
      </Box>
    );
  }

  return (
    <Box className="page-container animate-fade-in">
      <Button 
        component={Link} 
        to="/catalog" 
        startIcon={<ArrowBackIcon />} 
        sx={{ color: "#a0aec0", mb: 4, textTransform: "none", fontWeight: 600, "&:hover": { color: "#f5f6fa" } }}
      >
        Back to Catalog
      </Button>

      {/* Main Specs Presentation */}
      <Grid container spacing={6} sx={{ mb: 8 }}>
        <Grid item xs={12} md={6}>
          {/* Mock Instrument Display Case */}
          <Box 
            className="glass-panel"
            sx={{ 
              height: "400px", 
              background: "linear-gradient(135deg, rgba(79, 172, 254, 0.1) 0%, rgba(0, 242, 254, 0.05) 100%)",
              borderRadius: "24px",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
              position: "relative",
              border: "1px solid rgba(255, 255, 255, 0.08)",
              p: 4
            }}
          >
            <Typography variant="caption" sx={{ position: "absolute", top: 20, left: 24, color: "var(--text-secondary)", fontWeight: 700, letterSpacing: "1px" }}>
              ITEM ID: #{product.id}
            </Typography>
            <AccountTreeIcon sx={{ fontSize: 100, color: "#00f2fe", opacity: 0.8, filter: "drop-shadow(0 0 15px rgba(0, 242, 254, 0.4))", mb: 3 }} />
            <Typography variant="h5" sx={{ fontWeight: 800, textAlign: "center" }}>{product.brand}</Typography>
            <Typography variant="body2" sx={{ color: "var(--text-secondary)", mt: 1 }}>{product.category}</Typography>
          </Box>
        </Grid>

        <Grid item xs={12} md={6}>
          <Box sx={{ display: "flex", alignItems: "center", gap: 1.5, mb: 1.5 }}>
            <Chip label={product.category} size="small" sx={{ bgcolor: "rgba(0, 242, 254, 0.12)", color: "#00f2fe", fontWeight: 700 }} />
            <Chip label={product.skill_level} size="small" sx={{ bgcolor: "rgba(255,255,255,0.06)", color: "#a0aec0", fontWeight: 700 }} />
          </Box>

          <Typography variant="h3" sx={{ fontFamily: "'Outfit', sans-serif", fontWeight: 800, mb: 2, lineHeight: 1.1 }}>
            {product.name}
          </Typography>

          {/* Price & Rating Row */}
          <Box sx={{ display: "flex", gap: 4, alignItems: "center", mb: 3 }}>
            <Typography variant="h4" sx={{ color: "#00f2fe", fontWeight: 800 }}>
              ₹{product.price.toLocaleString("en-IN")}
            </Typography>
            <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
              <StarIcon sx={{ color: "#ffb400", fontSize: 24 }} />
              <Typography variant="h6" sx={{ fontWeight: 700 }}>{product.rating}</Typography>
              <Typography variant="body2" sx={{ color: "var(--text-muted)", ml: 0.5 }}>/ 5.0 Rating</Typography>
            </Box>
          </Box>

          <Divider sx={{ borderColor: "rgba(255,255,255,0.08)", mb: 3 }} />

          {/* AI Generated Highlight Summary */}
          <Paper 
            elevation={0}
            sx={{ 
              p: 2.5, 
              mb: 4, 
              bgcolor: "rgba(79, 172, 254, 0.08)", 
              border: "1px solid rgba(79, 172, 254, 0.25)",
              borderRadius: "12px",
              display: "flex",
              gap: 2
            }}
          >
            <AutoAwesomeIcon sx={{ color: "#00f2fe", mt: 0.3 }} />
            <Box>
              <Typography variant="caption" sx={{ color: "#4facfe", fontWeight: 800, letterSpacing: "0.5px", display: "block", mb: 0.5, textTransform: "uppercase" }}>
                AI Core Highlight
              </Typography>
              {loadingSummary ? (
                <CircularProgress size={16} sx={{ color: "#00f2fe", mt: 0.5 }} />
              ) : (
                <Typography variant="body2" sx={{ color: "#f5f6fa", lineHeight: 1.4, fontWeight: 500 }}>
                  "{summary}"
                </Typography>
              )}
            </Box>
          </Paper>

          <Typography variant="h6" sx={{ fontWeight: 700, mb: 1 }}>Specifications</Typography>
          <Typography variant="body1" sx={{ color: "var(--text-secondary)", lineHeight: 1.6, mb: 3 }}>
            {product.description}
          </Typography>

          <Box sx={{ mb: 2 }}>
            <Typography variant="subtitle2" sx={{ color: "var(--text-muted)", display: "inline-block", width: "100px", fontWeight: 700 }}>
              Brand:
            </Typography>
            <Typography variant="body1" sx={{ display: "inline-block", fontWeight: 600 }}>{product.brand}</Typography>
          </Box>
          <Box sx={{ mb: 2 }}>
            <Typography variant="subtitle2" sx={{ color: "var(--text-muted)", display: "inline-block", width: "100px", fontWeight: 700 }}>
              Skill Level:
            </Typography>
            <Typography variant="body1" sx={{ display: "inline-block", fontWeight: 600 }}>{product.skill_level}</Typography>
          </Box>
          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle2" sx={{ color: "var(--text-muted)", display: "inline-block", width: "100px", fontWeight: 700 }}>
              Genres:
            </Typography>
            <Box sx={{ display: "inline-flex", flexWrap: "wrap", gap: 1, verticalAlign: "middle" }}>
              {product.genres.map(g => (
                <Chip key={g} label={g} size="small" sx={{ bgcolor: "rgba(255,255,255,0.06)", color: "#a0aec0" }} />
              ))}
            </Box>
          </Box>
        </Grid>
      </Grid>

      <Divider sx={{ borderColor: "rgba(255,255,255,0.08)", my: 6 }} />

      {/* Accessories Section (Graph Edge) */}
      <Box sx={{ mb: 8 }}>
        <Box sx={{ display: "flex", alignItems: "center", gap: 1.5, mb: 3 }}>
          <ShoppingBagIcon sx={{ color: "#00e676" }} />
          <Typography variant="h4" sx={{ fontFamily: "'Outfit', sans-serif", fontWeight: 800 }}>
            Recommended Accessories
          </Typography>
          <Chip label="Mock Graph Edges" size="small" variant="outlined" sx={{ color: "#00e676", borderColor: "rgba(0, 230, 118, 0.3)" }} />
        </Box>
        
        {accessories.length === 0 ? (
          <Typography variant="body2" sx={{ color: "var(--text-muted)" }}>No specific accessories linked in graph database.</Typography>
        ) : (
          <Grid container spacing={3}>
            {accessories.map(item => (
              <Grid item xs={12} sm={6} md={3} key={item.id}>
                <ProductCard product={item} />
              </Grid>
            ))}
          </Grid>
        )}
      </Box>

      {/* Related Products Section (Graph Category Match) */}
      <Box sx={{ mb: 4 }}>
        <Box sx={{ display: "flex", alignItems: "center", gap: 1.5, mb: 3 }}>
          <AccountTreeIcon sx={{ color: "#00f2fe" }} />
          <Typography variant="h4" sx={{ fontFamily: "'Outfit', sans-serif", fontWeight: 800 }}>
            Similar Instruments
          </Typography>
          <Chip label="Category Similarity Nodes" size="small" variant="outlined" sx={{ color: "#00f2fe", borderColor: "rgba(0, 242, 254, 0.3)" }} />
        </Box>

        {related.length === 0 ? (
          <Typography variant="body2" sx={{ color: "var(--text-muted)" }}>No similar products matching categories.</Typography>
        ) : (
          <Grid container spacing={3}>
            {related.map(item => (
              <Grid item xs={12} sm={6} md={3} key={item.id}>
                <ProductCard product={item} />
              </Grid>
            ))}
          </Grid>
        )}
      </Box>
    </Box>
  );
}
