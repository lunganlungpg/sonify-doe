# Methods

A layout is a grid of $n = R C$ plots with one of $v$ treatments in each. $X$ is the $n \times v$ indicator matrix of the treatments, $r_t$ the number of plots of treatment $t$.

## 1. Three faults as numbers

**Confounding with rows and columns.** Let $P$ project onto the space spanned by the row and column indicators, and let $D = \mathrm{diag}(r_t)$. The information matrix after removing rows and columns, scaled by the replication, is

$$A = D^{-1/2} X^\top (I - P) X D^{-1/2} .$$

One eigenvalue belongs to the overall mean and is 0. The others, $e_1, \dots, e_{v-1} \in [0, 1]$, are the canonical efficiency factors. The efficiency is their harmonic mean

$$E = \frac{v-1}{\sum_i 1/e_i}, \qquad E = 0 \text{ if some } e_i = 0 .$$

With equal replication, $1/E$ is the average variance of a treatment difference relative to a trial with the same residual variance and no rows and columns. $E = 1$ holds exactly for layouts in which every treatment occurs equally often in every row and in every column.

**Clumping.** Moran's I of treatment *codes* would depend on the order of the names. We use it for the indicators $z_t = X_{\cdot t}$ and average with their variances as weights. With $p_t = r_t/n$ and the $W$ pairs of plots that share an edge,

$$I = \frac{\frac1W \sum_{(i,j)} \sum_t (z_{ti} - p_t)(z_{tj} - p_t)}{\sum_t p_t (1 - p_t)} .$$

If all treatments occur equally often at the edges of the field this is a rescaled count of like neighbours: with $S$ the share of neighbouring pairs with the same treatment, $I = (S - 1/v)/(1 - 1/v)$. If the treatments are assigned completely at random, every pair of plots has covariance $-p_t(1-p_t)/(n-1)$, so $\mathrm{E}(I) = -1/(n-1)$ whatever the shape of the field.

**Evenness of neighbours.** Among the unlike neighbours let $q_k$ be the share of the pair $k$ of treatments. $H = -\sum_k q_k \log q_k \thinspace / \log\binom v2$. $H = 1$ if every pair meets equally often.

## 2. From numbers to sound

| Fault | Sound | Formula |
| --- | --- | --- |
| Confounding | a drone of two voices, from pure fifth to tritone | $f_2/f_1 = 2^{\thinspace 1/2 + E(\log_2 1.5 - 1/2)}$ |
| Clumping | the lower voice is doubled and beats | $14 \cdot \max\lbrace 0, (I - I_0)/(1 - I_0)\rbrace $ beats per second, $I_0 = -1/(n-1)$ |
| Uneven neighbours | low rumble at 41 Hz | amplitude $0.6\thinspace (1 - H)$ |
| The layout itself | melody, one note per plot, row by row | minor pentatonic scale from 220 Hz |

Equal neighbours in a row become one long note, so clumps are heard in the melody too. The pentatonic scale has no semitones: the melody itself is never harsh, and what sounds wrong comes from the drone.

Beats: $\sin 2\pi (f - \tfrac b2) t + \sin 2\pi (f + \tfrac b2) t = 2 \cos(\pi b t) \sin(2 \pi f t)$, a tone whose loudness swells $b$ times per second.

**Columns of a design matrix.** Two columns with correlation $\rho$ sound with the interval for $E = 1 - |\rho|$: a pure fifth if they are orthogonal, a tritone if they are aliased.

## 3. Does the sound say what it should?

*Is it rougher when the layout is worse?* Sensory dissonance of a chord with partials $(f_i, a_i)$ after Plomp and Levelt, in the form of Sethares (1993):

$$\sum_{i<j} \min(a_i, a_j)\left(e^{-3.5\thinspace  s_{ij}} - e^{-5.75\thinspace  s_{ij}}\right), \qquad s_{ij} = \frac{0.24\thinspace |f_j - f_i|}{0.021 \min(f_i, f_j) + 19} .$$

The tests check that this grows steadily as $E$ falls from 1 to 0 and as $I$ rises to 1. This is a model of hearing, not an experiment with listeners.

*Is it all in there?* `listen` takes only the finished signal, finds the peaks of its spectrum and returns interval and beats. It recovers the interval to within 1 cent and the beats to within 0.1 per second.

## 4. What one layout cannot show

Randomisation is a property of the procedure, not of its result. Every layout that a procedure can produce, including a clumped one, is a legitimate outcome, and a systematic layout can have $E = 1$, no clumps, and no randomisation at all. `compare_with_random` therefore only reports how unusual the three numbers are among random layouts.
