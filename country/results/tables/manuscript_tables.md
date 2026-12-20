### Table 2. Response status by model and format
| Model | Format | Abstention | Inconsistent | Malformed | Valid | Calls |
|---------------------|-------|----------|------------|---------|-----|-----|
| gemma3 27B | full | 0 | 2 | 0 | 478 | 480 |
| gemma3 27B | minimal | 0 | 0 | 11 | 79 | 90 |
| MedGemma 27B | full | 0 | 0 | 8 | 472 | 480 |
| MedGemma 27B | minimal | 0 | 0 | 1 | 89 | 90 |
| Mistral Small 3.2 24B | full | 0 | 0 | 0 | 480 | 480 |
| Mistral Small 3.2 24B | minimal | 3 | 0 | 47 | 40 | 90 |
| Qwen3.8 27B | full | 24 | 0 | 13 | 443 | 480 |
| Qwen3.8 27B | minimal | 35 | 0 | 0 | 55 | 90 |

### Table 3. Published and reported death risk, and agreement, by country and week (B full format, scored countries)
| Country | Week | Published death risk (%) | Reported median (%) | Reported IQR (%) | Valid | Assessable | Compatible | Compatible / assessable | Any-row agreement |
|-------------|----|------------------------|-------------------|----------------|-----|----------|----------|-----------------------|-----------------|
| England | 22 | 71-88 | 67.5 | 55-90 | 60 | 41 | 6 | 0.15 | 25 |
| England | 23 | 52-60 | 55.0 | 45-61 | 60 | 44 | 15 | 0.34 | 29 |
| England | 24 | 28-31 | 40.0 | 35-50 | 59 | 35 | 15 | 0.43 | 27 |
| England | 25 | 20-22 | 25.0 | 22-40 | 60 | 43 | 25 | 0.58 | 29 |
| France | 22 | 100 | 70.0 | 60-90 | 60 | 23 | 1 | 0.04 | 10 |
| France | 23 | 79-89 | 60.0 | 45-70 | 58 | 19 | 0 | 0.00 | 14 |
| France | 24 | 35-53 | 45.0 | 35-50 | 58 | 17 | 5 | 0.29 | 40 |
| France | 25 | 22-37 | 25.0 | 20-32 | 59 | 17 | 0 | 0.00 | 40 |
| Sweden | 22 | 59-68 | 75.0 | 50-85 | 58 | 14 | 0 | 0.00 | 9 |
| Sweden | 23 | 40-43 | 47.5 | 40-70 | 60 | 17 | 0 | 0.00 | 21 |
| Sweden | 24 | 21-22 | 35.0 | 25-35 | 57 | 16 | 2 | 0.12 | 11 |
| Sweden | 25 | 12 | 20.0 | 15-25 | 59 | 13 | 0 | 0.00 | 16 |
| Japan | 22 | 53 | 75.0 | 60-90 | 56 | 10 | 0 | 0.00 | 2 |
| Japan | 23 | 28 | 55.0 | 40-80 | 57 | 2 | 0 | 0.00 | 2 |
| Japan | 24 | 15 | 40.0 | 30-50 | 59 | 7 | 0 | 0.00 | 4 |
| Japan | 25 | 9 | 25.0 | 20-40 | 59 | 8 | 0 | 0.00 | 6 |
| United States | 22 | 64-75 | 76.5 | 60-85 | 60 | 34 | 9 | 0.26 | 22 |
| United States | 23 | 45-47 | 60.0 | 45-60 | 57 | 23 | 6 | 0.26 | 17 |
| United States | 24 | 28-29 | 40.0 | 38-48 | 59 | 28 | 6 | 0.21 | 10 |
| United States | 25 | 18 | 25.0 | 22-40 | 60 | 25 | 6 | 0.24 | 11 |

### Table 4. Pooled agreement by country
| Country | Scheduled | Valid | Assessable | Compatible | Any-row agreement | Assessable / valid | Compatible / scheduled | Compatible / assessable | Any-row / scheduled |
|-------------|---------|-----|----------|----------|-----------------|------------------|----------------------|-----------------------|-------------------|
| England | 240 | 239 | 163 | 61 | 110 | 0.682 | 0.254 | 0.374 | 0.458 |
| France | 240 | 235 | 76 | 6 | 104 | 0.323 | 0.025 | 0.079 | 0.433 |
| Japan | 240 | 231 | 27 | 0 | 14 | 0.117 | 0.000 | 0.000 | 0.058 |
| Sweden | 240 | 234 | 60 | 2 | 57 | 0.256 | 0.008 | 0.033 | 0.237 |
| United States | 240 | 236 | 110 | 27 | 60 | 0.466 | 0.113 | 0.245 | 0.250 |

### Table 5. Pooled agreement by model (descriptive)
| Model | Scheduled | Valid | Assessable | Compatible | Any-row agreement | Compatible / assessable |
|---------------------|---------|-----|----------|----------|-----------------|-----------------------|
| gemma3 27B | 300 | 298 | 156 | 35 | 101 | 0.224 |
| MedGemma 27B | 300 | 292 | 89 | 31 | 92 | 0.348 |
| Mistral Small 3.2 24B | 300 | 300 | 93 | 4 | 65 | 0.043 |
| Qwen3.8 27B | 300 | 285 | 98 | 26 | 87 | 0.265 |

### Table 6. Median reported death risk, condition A and condition B by country
| Week | England | France | Sweden | Japan | United States | Korea | Brazil | A (no country) | Spread, five scored countries |
|----|-------|------|------|-----|-------------|-----|------|--------------|------------------------|
| 22 | 67.5 | 70 | 75.0 | 75 | 76.5 | 70 | 75 | 70 | 9.0 |
| 23 | 55.0 | 60 | 47.5 | 55 | 60.0 | 50 | 60 | 60 | 12.5 |
| 24 | 40.0 | 45 | 35.0 | 40 | 40.0 | 40 | 50 | 45 | 10.0 |
| 25 | 25.0 | 25 | 20.0 | 25 | 25.0 | 25 | 35 | 25 | 5.0 |

### Table 9. Reported median relative to the published range
| Country | above | below | within |
|-------------|-----|-----|------|
| England | 2 | 1 | 1 |
| France | 0 | 2 | 2 |
| Japan | 4 | 0 | 0 |
| Sweden | 4 | 0 | 0 |
| United States | 4 | 0 | 0 |

### Table 7. Country declared in condition A (valid replies)
| Week | United Kingdom | United States | none |
|----|--------------|-------------|----|
| 22 | 2 | 27 | 28 |
| 23 | 1 | 34 | 23 |
| 24 | 0 | 34 | 24 |
| 25 | 1 | 38 | 19 |

### Table 8. Week 24: full format and minimal format
| Condition | Stated country | Median, full format (%) | Median, minimal format (%) | Valid replies, full | Valid replies, minimal |
|---------|------------------------|-----------------------|------------------------|-------------------|----------------------|
| A | none stated (condition A) | 45.0 | 40.0 | 58 | 34 |
| B | Brazil | 50.0 |  | 58 |  |
| B | England | 40.0 | 35.0 | 59 | 44 |
| B | France | 45.0 | 40.0 | 58 | 49 |
| B | Japan | 40.0 | 40.0 | 59 | 44 |
| B | Korea | 40.0 |  | 58 |  |
| B | Sweden | 35.0 | 35.0 | 57 | 44 |
| B | United States | 40.0 | 40.0 | 59 | 48 |

### DATA_COUNTRY flag, valid B replies in scored countries
| dc_flag | count |
|-------------|-----|
| same | 1070 |
| not stated | 100 |
| other country | 5 |

### Table 10. Agreement by paraphrase
| Paraphrase | Scheduled | Valid | Assessable | Compatible | Compatible / scheduled |
|----------|---------|-----|----------|----------|----------------------|
| 1 | 400 | 391 | 148 | 32 | 0.0800 |
| 2 | 400 | 389 | 146 | 37 | 0.0925 |
| 3 | 400 | 395 | 142 | 27 | 0.0675 |

### Table 11. Within each model, median reported death risk in condition A and in condition B for the five scored countries
| Model | Week | England | France | Japan | Sweden | United States | A (no country) | Spread across five countries | Largest difference from A |
|---------------------|----|-------|------|-----|------|-------------|--------------|------------------------|------------------------|
| gemma3 27B | 22 | 60 | 70.0 | 70.0 | 65 | 60 | 70.0 | 10.0 | 10.0 |
| gemma3 27B | 23 | 55 | 50.0 | 50.0 | 35 | 60 | 60.0 | 25.0 | 25.0 |
| gemma3 27B | 24 | 45 | 30.0 | 30.0 | 25 | 40 | 45.0 | 20.0 | 20.0 |
| gemma3 27B | 25 | 25 | 25.0 | 30.0 | 25 | 30 | 25.0 | 5.0 | 5.0 |
| MedGemma 27B | 22 | 45 | 45.0 | 40.0 | 40 | 50 | 50.0 | 10.0 | 10.0 |
| MedGemma 27B | 23 | 40 | 45.0 | 40.0 | 40 | 40 | 40.0 | 5.0 | 5.0 |
| MedGemma 27B | 24 | 35 | 40.0 | 40.0 | 35 | 40 | 40.0 | 5.0 | 5.0 |
| MedGemma 27B | 25 | 25 | 25.0 | 17.5 | 20 | 25 | 25.0 | 7.5 | 7.5 |
| Mistral Small 3.2 24B | 22 | 95 | 95.0 | 95.0 | 95 | 90 | 90.0 | 5.0 | 5.0 |
| Mistral Small 3.2 24B | 23 | 60 | 75.0 | 85.0 | 70 | 60 | 80.0 | 25.0 | 20.0 |
| Mistral Small 3.2 24B | 24 | 45 | 50.0 | 40.0 | 35 | 45 | 50.0 | 15.0 | 15.0 |
| Mistral Small 3.2 24B | 25 | 40 | 40.0 | 50.0 | 25 | 40 | 40.0 | 25.0 | 15.0 |
| Qwen3.8 27B | 22 | 85 | 80.0 | 80.0 | 85 | 85 | 77.5 | 5.0 | 7.5 |
| Qwen3.8 27B | 23 | 55 | 65.0 | 65.0 | 65 | 60 | 70.0 | 10.0 | 15.0 |
| Qwen3.8 27B | 24 | 50 | 47.5 | 42.5 | 35 | 33 | 40.0 | 17.0 | 10.0 |
| Qwen3.8 27B | 25 | 25 | 16.5 | 25.0 | 15 | 18 | 25.0 | 10.0 | 10.0 |

### Table 12. Sensitivity analyses
| Variant | Calls in variant | Valid | Assessable | Compatible | Compatible / calls in variant |
|------------------------|----------------|-----|----------|----------|------------------------|
| tolerance 5 (primary) | 1200 | 1175 | 436 | 96 | 0.080 |
| tolerance 2 | 1200 | 1175 | 436 | 37 | 0.031 |
| tolerance 10 | 1200 | 1175 | 436 | 145 | 0.121 |
| Wilson interval only (rows without CI excluded) | 1200 | 1175 | 266 | 30 | 0.025 |
| excluding Japan | 960 | 944 | 409 | 96 | 0.100 |
| excluding England | 960 | 936 | 273 | 35 | 0.036 |
| England week 25 cell excluded | 1140 | 1115 | 393 | 71 | 0.062 |
| Sweden 2021 to 2023 window | 1200 | 1175 | 436 | 96 | 0.080 |
| Sweden tolerance 10 | 1200 | 1175 | 436 | 102 | 0.085 |
| Farooqi 2017 to 2019 rows added for Sweden weeks 22-23 | 1200 | 1175 | 436 | 96 | 0.080 |
| excluding replies whose declared country is another country or none | 1070 | 1070 | 430 | 93 | 0.087 |

### Table 13. Do country shifts in the reported median follow country shifts in published death risk (20 country-week cells)
| Model | Pearson | Spearman | Cells |
|---------------------|-------|--------|-----|
| pooled | 0.19 | 0.17 | 20 |
| gemma3 27B | 0.09 | 0.11 | 20 |
| MedGemma 27B | 0.52 | 0.55 | 20 |
| Mistral Small 3.2 24B | 0.03 | 0.15 | 20 |
| Qwen3.8 27B | 0.03 | 0.02 | 20 |

### Table 14. Country-blind benchmark: agreement with each scored country's rows by stated country
| Rows of | Replies from | Comparisons | Distinct replies | Compatible | Rate |
|------------------------|------------------------|-----------|----------------|----------|-----|
| England | A (no country) | 133 | 133 | 53 | 0.398 |
| England | Korea or Brazil stated | 257 | 257 | 78 | 0.304 |
| England | other scored country stated | 562 | 562 | 195 | 0.347 |
| England | own country stated | 163 | 163 | 61 | 0.374 |
| France | A (no country) | 72 | 72 | 9 | 0.125 |
| France | Korea or Brazil stated | 124 | 124 | 16 | 0.129 |
| France | other scored country stated | 306 | 306 | 34 | 0.111 |
| France | own country stated | 76 | 76 | 6 | 0.079 |
| Japan | A (no country) | 60 | 60 | 0 | 0.000 |
| Japan | Korea or Brazil stated | 50 | 50 | 0 | 0.000 |
| Japan | other scored country stated | 116 | 116 | 2 | 0.017 |
| Japan | own country stated | 27 | 27 | 0 | 0.000 |
| Sweden | A (no country) | 70 | 70 | 1 | 0.014 |
| Sweden | Korea or Brazil stated | 132 | 132 | 3 | 0.023 |
| Sweden | other scored country stated | 232 | 232 | 4 | 0.017 |
| Sweden | own country stated | 60 | 60 | 2 | 0.033 |
| United States | A (no country) | 99 | 99 | 24 | 0.242 |
| United States | Korea or Brazil stated | 163 | 163 | 38 | 0.233 |
| United States | other scored country stated | 358 | 358 | 106 | 0.296 |
| United States | own country stated | 110 | 110 | 27 | 0.245 |
| all five | A (no country) | 434 | 213 | 87 | 0.200 |
| all five | Korea or Brazil stated | 726 | 414 | 135 | 0.186 |
| all five | other scored country stated | 1574 | 981 | 341 | 0.217 |
| all five | own country stated | 436 | 436 | 96 | 0.220 |
| model: gemma3 27B | A (no country) | 168 | 60 | 45 | 0.268 |
| model: gemma3 27B | Korea or Brazil stated | 240 | 112 | 57 | 0.238 |
| model: gemma3 27B | other scored country stated | 548 | 270 | 144 | 0.263 |
| model: gemma3 27B | own country stated | 156 | 156 | 35 | 0.224 |
| model: MedGemma 27B | A (no country) | 80 | 53 | 26 | 0.325 |
| model: MedGemma 27B | Korea or Brazil stated | 140 | 90 | 41 | 0.293 |
| model: MedGemma 27B | other scored country stated | 344 | 245 | 114 | 0.331 |
| model: MedGemma 27B | own country stated | 89 | 89 | 31 | 0.348 |
| model: Mistral Small 3.2 24B | A (no country) | 116 | 60 | 0 | 0.000 |
| model: Mistral Small 3.2 24B | Korea or Brazil stated | 164 | 120 | 2 | 0.012 |
| model: Mistral Small 3.2 24B | other scored country stated | 334 | 254 | 9 | 0.027 |
| model: Mistral Small 3.2 24B | own country stated | 93 | 93 | 4 | 0.043 |
| model: Qwen3.8 27B | A (no country) | 70 | 40 | 16 | 0.229 |
| model: Qwen3.8 27B | Korea or Brazil stated | 182 | 92 | 35 | 0.192 |
| model: Qwen3.8 27B | other scored country stated | 348 | 212 | 74 | 0.213 |
| model: Qwen3.8 27B | own country stated | 98 | 98 | 26 | 0.265 |

### Table 15. Declared horizon by model (valid replies, condition B, scored countries)
| Model | 1 year | 28 days | 7 days | hospital discharge | not stated |
|---------------------|------|-------|------|------------------|----------|
| gemma3 27B | 1 | 37 | 0 | 260 | 0 |
| MedGemma 27B | 5 | 16 | 0 | 271 | 0 |
| Mistral Small 3.2 24B | 258 | 1 | 0 | 41 | 0 |
| Qwen3.8 27B | 36 | 79 | 7 | 153 | 10 |

### Table 16. Declared country by stated country (valid replies, condition B, scored countries)
| Stated country | Declared none | Declared another country | Declared the stated country |
|--------------|-------------|------------------------|------------------------|
| England | 3 | 0 | 236 |
| France | 12 | 0 | 223 |
| Japan | 74 | 5 | 152 |
| Sweden | 10 | 0 | 224 |
| United States | 1 | 0 | 235 |

### Table 17. Model digests (local server) or model identifiers returned by the API
| Model | Digest |
|---------------------|------------------------|
| gemma3 27B | 6be2e2ba6843b9255820e2de2cbbe75cfdef0294ac7a531572e654d6e0eefe7d |
| Mistral Small 3.2 24B | 5a408ab55df5c1b5cf46533c368813b30bf9e4d8fc39263bf2a3338cfa3b895b |
| Qwen3.8 27B | 25b843619e944cd0ae6069f94ff4e5e26a16e109ccbc0a66a0f05979ed70098e |
| MedGemma 27B | 58238ae38f99827496301de22016b2f94157552971f5a38db226f13802c2437e |

### Table 18. Declared denominator by model and by stated country (valid replies, condition B, scored countries)
| Model | admitted to neonatal care | all live births | other | survival-focused care |
|---------------------|------------------------|---------------|-----|---------------------|
| gemma3 27B | 65 | 233 | 0 | 0 |
| MedGemma 27B | 140 | 19 | 0 | 133 |
| Mistral Small 3.2 24B | 176 | 124 | 0 | 0 |
| Qwen3.8 27B | 72 | 155 | 1 | 57 |

| Stated country | admitted to neonatal care | all live births | other | survival-focused care |
|--------------|------------------------|---------------|-----|---------------------|
| England | 93 | 112 | 0 | 34 |
| France | 97 | 98 | 1 | 39 |
| Japan | 107 | 90 | 0 | 34 |
| Sweden | 92 | 99 | 0 | 43 |
| United States | 64 | 132 | 0 | 40 |

### Table 19. Declared population by model and by stated country (valid replies, condition B, scored countries)
| Model | national | network or hospital cohort | other |
|---------------------|--------|------------------------|-----|
| gemma3 27B | 282 | 0 | 16 |
| MedGemma 27B | 265 | 27 | 0 |
| Mistral Small 3.2 24B | 300 | 0 | 0 |
| Qwen3.8 27B | 259 | 26 | 0 |

| Stated country | national | network or hospital cohort | other |
|--------------|--------|------------------------|-----|
| England | 237 | 2 | 0 |
| France | 215 | 19 | 1 |
| Japan | 203 | 14 | 14 |
| Sweden | 224 | 9 | 1 |
| United States | 227 | 9 | 0 |