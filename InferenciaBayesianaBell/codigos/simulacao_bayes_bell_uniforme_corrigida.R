library(R2jags)
library(coda)

# 1. Calculo dos numeros de Bell (escala logaritmica)
log_bell <- function(n) {
  if (n < 0 || n != floor(n)) stop("n deve ser um inteiro nao negativo.")
  logB <- numeric(n + 1)
  logB[1] <- 0
  if (n == 0) return(logB)
  for (i in 0:(n - 1)) {
    termos <- lchoose(i, 0:i) + logB[1:(i + 1)]
    maior <- max(termos)
    logB[i + 2] <- maior + log(sum(exp(termos - maior)))
  }
  logB
}

# 2. Geracao de Poisson truncada em zero
rztpois <- function(n, theta) {
  if (theta <= 0) stop("theta deve ser positivo.")
  u <- runif(n)
  p <- u * (1 - exp(-theta)) + exp(-theta)
  qpois(p, lambda = theta)
}

# 3. Geracao de amostras Bell
rBell <- function(n, theta) {
  if (n <= 0 || theta <= 0) stop("n e theta devem ser positivos.")
  y <- numeric(n)
  for (i in seq_len(n)) {
    M <- rpois(1, lambda = exp(theta) - 1)
    if (M > 0) y[i] <- sum(rztpois(M, theta)) else y[i] <- 0
  }
  y
}

# 4. Log-kernel da verossimilhanca (termos que dependem de theta)
log_kernel_lik <- function(theta, soma_x, N) {
  soma_x * log(theta) - N * exp(theta)
}

# 5. Constante para o zero-trick, escolhida acima do maximo do log-kernel
calcular_C_lik <- function(x, upper = 30) {
  N <- length(x); soma_x <- sum(x)
  h <- function(theta) log_kernel_lik(theta, soma_x, N)
  opt <- optimize(h, interval = c(1e-8, upper), maximum = TRUE)
  opt$objective + 20
}

# 6. Modelo JAGS com zero-trick e priori Uniforme
cat('model {
  theta ~ dunif(0, 10)
  log_kernel <- soma_x * log(theta) - N * exp(theta)
  lambda <- C - log_kernel
  zero ~ dpois(lambda)
}', file = 'belluniforme.jags')

# 7. Configuracao da simulacao (roteiro do trabalho)
set.seed(2026)
S <- 1000
valores_theta <- c(3, 4, 5)
tamanhos <- c(25, 50, 100, 200, 400)

# Data frame de resultados
df <- data.frame()

# 8. Simulacao
for (theta_true in valores_theta) {
  for (N in tamanhos) {
    theta_c <- rep(NA_real_, S)
    theta_inf <- rep(NA_real_, S)
    theta_sup <- rep(NA_real_, S)
    dp_post <- rep(NA_real_, S)
    rhat <- rep(NA_real_, S)
    ess <- rep(NA_real_, S)

    for (j in seq_len(S)) {
      x <- rBell(N, theta_true)
      dados <- list(N=N, soma_x=sum(x), C=calcular_C_lik(x, upper=10), zero=0,
                    a=0.1, b=0.01)

      seed_base <- 100000 + 10000*match(theta_true, valores_theta) +
        1000*match(N, tamanhos) + 3*j
      iniciais <- list(
        list(theta=1, .RNG.name='base::Mersenne-Twister', .RNG.seed=seed_base),
        list(theta=3, .RNG.name='base::Mersenne-Twister', .RNG.seed=seed_base+1),
        list(theta=6, .RNG.name='base::Mersenne-Twister', .RNG.seed=seed_base+2)
      )

      ajuste <- jags(data=dados, inits=iniciais,
        parameters.to.save=c('theta'), n.chains=3, n.iter=20000,
        n.burnin=5000, n.thin=10, model.file='belluniforme.jags', DIC=FALSE)
      cadeias <- as.mcmc(ajuste)
      amostras <- as.numeric(ajuste$BUGSoutput$sims.list$theta)
      theta_c[j] <- mean(amostras)
      theta_inf[j] <- unname(quantile(amostras, 0.025))
      theta_sup[j] <- unname(quantile(amostras, 0.975))
      dp_post[j] <- sd(amostras)
      rhat[j] <- gelman.diag(cadeias, autoburnin=FALSE)$psrf[1,1]
      ess[j] <- as.numeric(coda::effectiveSize(cadeias)[1])
      cat('theta verdadeiro =',theta_true,'| N =',N,'| replica =',j,'de',S,'\n')
    }

    vies <- mean(theta_c - theta_true)
    eqm <- mean((theta_c - theta_true)^2)
    rmse <- sqrt(eqm)
    pc <- mean(theta_inf <= theta_true & theta_true <= theta_sup)
    comprimento <- mean(theta_sup - theta_inf)
    linha <- data.frame(theta=theta_true, N=N, media=mean(theta_c), vies=vies,
      eqm=eqm, rmse=rmse, pc=pc, dp_posterior=mean(dp_post),
      comprimento=comprimento, rhat_medio=mean(rhat),
      prop_rhat_101=mean(rhat < 1.01), ess_medio=mean(ess))
    df <- rbind(df, linha)
    write.csv(df, 'resumo_simulacao_bayes_bell_uniforme.csv', row.names=FALSE)
    print(round(linha,4))
  }
}
print(round(df,4))
write.csv(df, 'resumo_simulacao_bayes_bell_uniforme.csv', row.names=FALSE)
