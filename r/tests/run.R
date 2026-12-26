# Compare the R numbers with those of the Python package (r/tests/cases.csv).
here <- if (dir.exists("r")) "r" else "."
source(file.path(here, "sonify.R"))
cases <- read.csv(file.path(here, "tests", "cases.csv"), stringsAsFactors = FALSE)
for (i in seq_len(nrow(cases))) {
  g <- do.call(rbind, strsplit(strsplit(cases$layout[i], "/")[[1]], ""))
  d <- diagnose(g)
  stopifnot(all.equal(unlist(d[1:3]), unlist(cases[i, c("efficiency", "clumping", "evenness")]),
                      tolerance = 1e-7))
}
df <- expand.grid(row = 1:4, col = 1:4)
df$treatment <- LETTERS[(df$row + df$col) %% 4 + 1]
f <- tempfile(fileext = ".wav")
s <- sonify(df, f, seconds = 1)
stopifnot(file.size(f) == 44 + 2 * 44100, max(abs(s$signal)) <= 1,
          abs(s$diagnosis$efficiency - 1) < 1e-9)
cat("all", nrow(cases), "layouts agree with Python\n")
