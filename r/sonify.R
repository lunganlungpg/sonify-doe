# Hear the faults of a field layout: the core of sonifydoe in base R.
# source("sonify.R"); sonify(layout_matrix, "field.wav")
# design_df with columns row, col, treatment works too.

.as_grid <- function(x) {
  if (is.data.frame(x) && all(c("row", "col", "treatment") %in% names(x))) {
    r <- match(x$row, sort(unique(x$row))); k <- match(x$col, sort(unique(x$col)))
    g <- matrix(NA_character_, max(r), max(k)); g[cbind(r, k)] <- as.character(x$treatment)
    x <- g
  }
  x <- as.matrix(x)
  if (anyNA(x)) stop("the layout has empty plots")
  if (min(dim(x)) < 2) stop("a layout needs at least two rows and two columns")
  f <- match(x, sort(unique(as.vector(x))))
  matrix(f, nrow(x), ncol(x))
}

diagnose <- function(x) {
  g <- .as_grid(x); v <- max(g); n <- length(g)
  X <- outer(as.vector(g), seq_len(v), "==") + 0
  X <- sweep(X, 2, sqrt(colSums(X)), "/")
  Z <- cbind(outer(as.vector(row(g)), seq_len(nrow(g)), "=="),
             outer(as.vector(col(g)), seq_len(ncol(g)), "==")) + 0
  s <- svd(Z); U <- s$u[, s$d > 1e-9, drop = FALSE]
  M <- X - U %*% crossprod(U, X)
  e <- sort(eigen(crossprod(M), symmetric = TRUE, only.values = TRUE)$values)[-1]
  efficiency <- if (e[1] < 1e-9) 0 else length(e) / sum(1 / e)
  a <- c(g[, -ncol(g)], g[-nrow(g), ]); b <- c(g[, -1], g[-1, ])
  p <- tabulate(g, v) / n
  clumping <- sum(sapply(seq_len(v), function(t) mean(((a == t) - p[t]) * ((b == t) - p[t])))) /
    sum(p * (1 - p))
  unlike <- a != b
  evenness <- if (!any(unlike)) 0 else if (v == 2) 1 else {
    q <- as.vector(table(pmin(a, b)[unlike] * (v + 1) + pmax(a, b)[unlike])) / sum(unlike)
    -sum(q * log(q)) / log(v * (v - 1) / 2)
  }
  list(efficiency = efficiency, clumping = clumping, evenness = evenness, plots = n, grid = g)
}

.write_wav <- function(y, path, rate) {
  con <- file(path, "wb"); on.exit(close(con))
  int <- function(x, size) writeBin(as.integer(x), con, size = size, endian = "little")
  bytes <- 2 * length(y)
  writeChar("RIFF", con, eos = NULL); int(36 + bytes, 4); writeChar("WAVEfmt ", con, eos = NULL)
  int(16, 4); int(1, 2); int(1, 2); int(rate, 4); int(2 * rate, 4); int(2, 2); int(16, 2)
  writeChar("data", con, eos = NULL); int(bytes, 4)
  int(pmin(pmax(y, -1), 1) * 32767, 2)
}

sonify <- function(x, path = NULL, seconds = 5, rate = 44100) {
  d <- diagnose(x); n <- as.integer(seconds * rate); s <- (seq_len(n) - 1) / rate
  root <- 110; clip <- function(z) min(max(z, 0), 1)
  base <- -1 / (d$plots - 1)
  half <- 14 * clip((d$clumping - base) / (1 - base)) / 2
  ratio <- 2^(0.5 + clip(d$efficiency) * (log2(1.5) - 0.5))
  y <- numeric(n)
  for (k in 1:4) {
    a <- c(1, 0.5, 0.33, 0.25)[k]
    y <- y + a / 2 * sin(2 * pi * k * (root - half) * s) + a / 2 * sin(2 * pi * k * (root + half) * s) +
      a * sin(2 * pi * k * root * ratio * s)
  }
  y <- 0.24 * (y + 0.6 * (1 - clip(d$evenness)) * sin(2 * pi * 41.2 * s))
  plot_of <- pmin(floor((seq_len(n) - 1) / n * d$plots) + 1, d$plots)  # row by row
  note <- as.vector(t(d$grid))[plot_of] - 1
  f <- 220 * 2^(note %/% 5 + c(0, 3, 5, 7, 10)[note %% 5 + 1] / 12)
  first <- c(TRUE, diff(note) != 0 | diff((plot_of - 1) %/% ncol(d$grid)) != 0)
  since <- s - s[which(first)][cumsum(first)]
  y <- y + 0.21 * (sin(2 * pi * f * since) + 0.3 * sin(4 * pi * f * since)) * exp(-1.5 * since)
  y <- y / max(1, abs(y))
  if (!is.null(path)) .write_wav(y, path, rate)
  invisible(list(signal = y, rate = rate, diagnosis = d[1:3]))
}
