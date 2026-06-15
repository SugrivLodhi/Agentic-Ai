import React, { useState, useEffect } from "react";
import axios from "axios";
import { Grid, Box, Typography, TextField, MenuItem, FormControl, InputLabel, Select, Slider, RadioGroup, FormControlLabel, Radio, FormGroup, Checkbox, FormLabel, Button, CircularProgress } from "@mui/material";
import ProductCard from "../components/ProductCard";

const categories = [
  "All",
  "Acoustic Guitar",
  "Electric Guitar",
  "Classical Guitar",
  "Keyboard",
  "Digital Piano",
  "Synthesizer",
  "MIDI Controller",
  "Acoustic Drums",
  "Electronic Drums",
  "Violin",
  "Flute",
  "Alto Saxophone",
  "Microphone",
  "Audio Interface",
  "Headphones",
  "Studio Monitor",
  "Amplifier",
  "Guitar Pedal",
  "Guitar Accessory",
  "Keyboard Accessory",
  "Drum Accessory",
  "Violin Accessory",
  "Saxophone Accessory"
];

const brands = [
  "Yamaha", "Fender", "Gibson", "Epiphone", "Ibanez", "Casio", "Roland", "Korg",
  "Pearl", "Mapex", "Alesis", "Stentor", "Cecilio", "Jupiter", "Jean Paul",
  "Shure", "Audio-Technica", "Focusrite", "KRK", "Sennheiser", "Marshall",
  "Boss", "Dunlop", "D'Addario", "Ernie Ball", "Snark", "Vic Firth", "Pirastro",
  "Vandoren", "Pioneer", "Akai", "Novation"
];

export default function Catalog() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Filters State
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("All");
  const [selectedSkill, setSelectedSkill] = useState("All");
  const [priceRange, setPriceRange] = useState([0, 220000]);
  const [selectedBrands, setSelectedBrands] = useState([]);
  const [sortBy, setSortBy] = useState("rating-desc");

  useEffect(() => {
    setLoading(true);
    axios.get("http://localhost:8000/api/products")
      .then(res => {
        setProducts(res.data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setError("Could not load products. Make sure the backend is running at localhost:8000");
        setLoading(false);
      });
  }, []);

  const handleBrandChange = (brand) => {
    if (selectedBrands.includes(brand)) {
      setSelectedBrands(selectedBrands.filter(b => b !== brand));
    } else {
      setSelectedBrands([...selectedBrands, brand]);
    }
  };

  const handlePriceChange = (event, newValue) => {
    setPriceRange(newValue);
  };

  const resetFilters = () => {
    setSearchQuery("");
    setSelectedCategory("All");
    setSelectedSkill("All");
    setPriceRange([0, 220000]);
    setSelectedBrands([]);
    setSortBy("rating-desc");
  };

  // Filter & Sort Logic
  const filteredProducts = products.filter(product => {
    const matchesSearch = product.name.toLowerCase().includes(searchQuery.toLowerCase()) || 
                          product.brand.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCategory = selectedCategory === "All" || product.category === selectedCategory;
    const matchesSkill = selectedSkill === "All" || product.skill_level.toLowerCase() === selectedSkill.toLowerCase();
    const matchesPrice = product.price >= priceRange[0] && product.price <= priceRange[1];
    const matchesBrand = selectedBrands.length === 0 || selectedBrands.includes(product.brand);

    return matchesSearch && matchesCategory && matchesSkill && matchesPrice && matchesBrand;
  }).sort((a, b) => {
    if (sortBy === "price-asc") return a.price - b.price;
    if (sortBy === "price-desc") return b.price - a.price;
    if (sortBy === "rating-desc") return b.rating - a.rating;
    return 0;
  });

  return (
    <Box className="page-container animate-fade-in">
      <Typography variant="h3" sx={{ fontFamily: "'Outfit', sans-serif", fontWeight: 800, mb: 1 }}>
        Instrument Catalog
      </Typography>
      <Typography variant="body1" sx={{ color: "var(--text-secondary)", mb: 4 }}>
        Browse and filter through our selection of 52 instruments and studio gear.
      </Typography>

      {error && (
        <Box sx={{ p: 3, mb: 4, bgcolor: "rgba(239, 83, 80, 0.1)", border: "1px solid #ef5350", borderRadius: "8px", color: "#ef5350" }}>
          <Typography>{error}</Typography>
        </Box>
      )}

      {loading ? (
        <Box sx={{ display: "flex", justifyContent: "center", py: 8 }}>
          <CircularProgress sx={{ color: "#00f2fe" }} />
        </Box>
      ) : (
        <Grid container spacing={4}>
          {/* Sidebar Filters */}
          <Grid item xs={12} md={3}>
            <Box className="glass-panel" sx={{ p: 3, bgcolor: "rgba(255, 255, 255, 0.01)" }}>
              <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", mb: 3 }}>
                <Typography variant="h6" sx={{ fontWeight: 700 }}>Filters</Typography>
                <Button size="small" onClick={resetFilters} sx={{ color: "#00f2fe", fontWeight: 700, textTransform: "none" }}>
                  Reset All
                </Button>
              </Box>

              {/* Search input */}
              <Box sx={{ mb: 3 }}>
                <TextField
                  fullWidth
                  label="Search Name / Brand"
                  variant="outlined"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  sx={{
                    "& .MuiOutlinedInput-root": {
                      color: "#f5f6fa",
                      "& fieldset": { borderColor: "rgba(255,255,255,0.1)" },
                      "&:hover fieldset": { borderColor: "rgba(255,255,255,0.2)" },
                      "&.Mui-focused fieldset": { borderColor: "#00f2fe" }
                    },
                    "& .MuiInputLabel-root": { color: "#a0aec0" },
                    "& .MuiInputLabel-root.Mui-focused": { color: "#00f2fe" }
                  }}
                />
              </Box>

              {/* Category selector */}
              <Box sx={{ mb: 3 }}>
                <FormControl fullWidth>
                  <InputLabel id="category-label" sx={{ color: "#a0aec0" }}>Category</InputLabel>
                  <Select
                    labelId="category-label"
                    value={selectedCategory}
                    label="Category"
                    onChange={(e) => setSelectedCategory(e.target.value)}
                    sx={{
                      color: "#f5f6fa",
                      ".MuiOutlinedInput-notchedOutline": { borderColor: "rgba(255,255,255,0.1)" },
                      "&:hover .MuiOutlinedInput-notchedOutline": { borderColor: "rgba(255,255,255,0.2)" },
                      "&.Mui-focused .MuiOutlinedInput-notchedOutline": { borderColor: "#00f2fe" }
                    }}
                  >
                    {categories.map(cat => (
                      <MenuItem key={cat} value={cat}>{cat}</MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Box>

              {/* Skill level */}
              <Box sx={{ mb: 3 }}>
                <FormLabel sx={{ color: "#a0aec0", fontWeight: 700, display: "block", mb: 1 }}>Skill Level</FormLabel>
                <RadioGroup value={selectedSkill} onChange={(e) => setSelectedSkill(e.target.value)}>
                  <FormControlLabel value="All" control={<Radio sx={{ color: "rgba(255,255,255,0.3)", "&.Mui-checked": { color: "#00f2fe" } }} />} label="All Levels" />
                  <FormControlLabel value="Beginner" control={<Radio sx={{ color: "rgba(255,255,255,0.3)", "&.Mui-checked": { color: "#00f2fe" } }} />} label="Beginner" />
                  <FormControlLabel value="Intermediate" control={<Radio sx={{ color: "rgba(255,255,255,0.3)", "&.Mui-checked": { color: "#00f2fe" } }} />} label="Intermediate" />
                  <FormControlLabel value="Advanced" control={<Radio sx={{ color: "rgba(255,255,255,0.3)", "&.Mui-checked": { color: "#00f2fe" } }} />} label="Advanced" />
                </RadioGroup>
              </Box>

              {/* Price range */}
              <Box sx={{ mb: 3 }}>
                <Typography id="price-slider" gutterBottom sx={{ color: "#a0aec0", mb: 1, fontWeight: 700 }}>
                  Price Range (INR)
                </Typography>
                <Slider
                  value={priceRange}
                  onChange={handlePriceChange}
                  valueLabelDisplay="auto"
                  min={0}
                  max={220000}
                  step={1000}
                  sx={{
                    color: "#00f2fe",
                    "& .MuiSlider-valueLabel": { bgcolor: "var(--bg-tertiary)", color: "#f5f6fa" }
                  }}
                />
                <Box sx={{ display: "flex", justifyContent: "space-between", mt: 1 }}>
                  <Typography variant="caption" sx={{ color: "#a0aec0" }}>₹{priceRange[0].toLocaleString()}</Typography>
                  <Typography variant="caption" sx={{ color: "#a0aec0" }}>₹{priceRange[1].toLocaleString()}</Typography>
                </Box>
              </Box>

              {/* Brand filter list */}
              <Box>
                <Typography sx={{ color: "#a0aec0", fontWeight: 700, mb: 1 }}>Brands</Typography>
                <Box sx={{ maxHeight: "180px", overflowY: "auto", pr: 1, border: "1px solid rgba(255,255,255,0.05)", borderRadius: "8px", p: 1 }}>
                  <FormGroup>
                    {brands.map(brand => (
                      <FormControlLabel
                        key={brand}
                        control={
                          <Checkbox
                            checked={selectedBrands.includes(brand)}
                            onChange={() => handleBrandChange(brand)}
                            sx={{ color: "rgba(255,255,255,0.3)", "&.Mui-checked": { color: "#00f2fe" } }}
                          />
                        }
                        label={brand}
                      />
                    ))}
                  </FormGroup>
                </Box>
              </Box>
            </Box>
          </Grid>

          {/* Catalog Grid */}
          <Grid item xs={12} md={9}>
            {/* Sorting Header */}
            <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", mb: 3 }}>
              <Typography variant="body2" sx={{ color: "var(--text-secondary)" }}>
                Showing {filteredProducts.length} products
              </Typography>
              <FormControl size="small" sx={{ minWidth: 150 }}>
                <InputLabel id="sort-label" sx={{ color: "#a0aec0" }}>Sort By</InputLabel>
                <Select
                  labelId="sort-label"
                  value={sortBy}
                  label="Sort By"
                  onChange={(e) => setSortBy(e.target.value)}
                  sx={{
                    color: "#f5f6fa",
                    ".MuiOutlinedInput-notchedOutline": { borderColor: "rgba(255,255,255,0.1)" },
                    "&:hover .MuiOutlinedInput-notchedOutline": { borderColor: "rgba(255,255,255,0.2)" },
                    "&.Mui-focused .MuiOutlinedInput-notchedOutline": { borderColor: "#00f2fe" }
                  }}
                >
                  <MenuItem value="rating-desc">Highest Rating</MenuItem>
                  <MenuItem value="price-asc">Price: Low to High</MenuItem>
                  <MenuItem value="price-desc">Price: High to Low</MenuItem>
                </Select>
              </FormControl>
            </Box>

            {filteredProducts.length === 0 ? (
              <Box className="glass-panel" sx={{ p: 8, textAlign: "center", bgcolor: "rgba(255,255,255,0.01)" }}>
                <Typography variant="h6" sx={{ color: "var(--text-secondary)", mb: 1 }}>No products found</Typography>
                <Typography variant="body2" sx={{ color: "var(--text-muted)" }}>Try modifying your filter settings or search query.</Typography>
              </Box>
            ) : (
              <Grid container spacing={3}>
                {filteredProducts.map(product => (
                  <Grid item xs={12} sm={6} md={4} key={product.id}>
                    <ProductCard product={product} />
                  </Grid>
                ))}
              </Grid>
            )}
          </Grid>
        </Grid>
      )}
    </Box>
  );
}
