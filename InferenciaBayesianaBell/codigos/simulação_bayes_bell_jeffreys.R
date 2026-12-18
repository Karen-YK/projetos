library(R2jags)
library(coda)

# 1. Calculo dos numeros de Bell. A escala  logarítmica
# evita problemas quando o número de Bell for grande
log_bell <- function(n) {
  if (n < 0 || n != floor(n)) {
    stop("n deve ser um inteiro não negativo.")
  }
  logB <- numeric(n + 1)
  logB[1] <- 0
  if (n == 0) return(logB)
  for (i in 0:(n - 1)) {
    termos <- lchoose(i, 0:i) + logB[1:(i + 1)]
    maior <- max(termos)
    logB[i + 2] <- maior + log(sum(exp(termos - maior)))
  }
  return(logB)
}

# 2. Função de probabilidade na escala logarítmica
log_dBell <- function(y, theta) {
  if (theta <= 0 || any(y < 0) || any(y != floor(y))) {
    stop("Valores invalidos para y ou theta.")
  }
  logB <- log_bell(max(y))
  log_prob <- logB[y + 1] +
    y * log(theta) +
    1 - exp(theta) -
    lgamma(y + 1)
  return(log_prob)
}

# 3. Função de probabilidade
dBell <- function(y, theta) {
  exp(log_dBell(y, theta))
}

# 4. Geracao de n variáveis Poisson zero-truncada
rztpois <- function(n, theta) {
  if (theta <= 0) {
    stop("theta deve ser positivo.")
  }
  u <- runif(n)
  p <- u * (1 - exp(-theta)) + exp(-theta)
  return(qpois(p, lambda = theta))
}
  
# 5. Geração de uma amostra da distribuição discreta
rBell <- function(n, theta) {
  if (n <= 0 || theta <= 0) {
    stop("n e theta devem ser positivos.")
  }
  y <- numeric(n)
  for (i in 1:n) {
    N <- rpois(1, lambda = exp(theta) - 1)
    if (N > 0) {
      y[i] <- sum(rztpois(N, theta))
    } else {
      y[i] <- 0
    }
  }
  return(y)
}

# 6. Modelo JAGS (zero trick)
# -ln(P(X=x) = lgamma(y+1) - y*log(theta) + exp(theta) - 1 - logB[y+1]
# P(X=x) = exp(-x/beta) * [(1+x/beta)-(1+(x+1)/beta)*exp(-1/beta)]
cat('model {
  # Distribuicao auxiliar Gama(1,1)
  theta ~ dgamma(1, 1)
  
  # Logaritmo do nucleo da posteriori
  log_kernel <- 
    (soma_x - 0.5) * log(theta) -
    N * exp(theta) +
    1.5 * theta +
    0.5 * log(theta + 1)
    
  # Zero-trick
  lambda <- C - log_kernel
  zero ~ dpois(lambda)
}', file = 'belljeffreys.jags')

# 6.1. Calculo da constante C para o Zero-trick

calcular_C_jeffreys <- function(x) {
  
  N <- length(x)
  soma_x <- sum(x)
  
  if (soma_x <= 0) {
    stop("A amostra deve possuir pelo menos uma contagem positiva.")
  }
  
  h <- function(theta) {
    
    (soma_x - 0.5) * log(theta) -
      N * exp(theta) +
      1.5 * theta +
      0.5 * log(theta + 1)
    
  }
  
  # Derivada do nucleo
  dh <- function(theta) {
    
    (soma_x - 0.5) / theta -
      N * exp(theta) +
      1.5 +
      0.5 / (theta + 1)
    
  }
  
  inferior <- 1e-8
  superior <- 30
  
  # Verificar se o maximo esta dentro do intervalo
  if (dh(inferior) <= 0 || dh(superior) >= 0) {
    stop("Ajustar o intervalo utilizado no calculo de C.")
  }
  
  resultado <- optimize(
    h,
    interval = c(inferior, superior),
    maximum = TRUE
  )
  
  C <- resultado$objective + 10
  
  return(C)
}

# 7. Configuracao da simulacao
set.seed(2026)
S <- 1000
valores_theta <- c(3, 4, 5)
tamanhos <- c(25, 50, 100, 200, 400)

# Resultado final: uma linha para cada combinacao de tetha e N
df <- data.frame()

# 8. Repeticao dos cenarios
for (theta in valores_theta) {
  for (N in tamanhos) {
    
    # Guardar uma estimativa e um intervalo por replica
    theta_c <- rep(NA_real_, S)
    theta_inf <- rep(NA_real_, S)
    theta_sup <- rep(NA_real_, S)
    dp_post <- rep(NA_real_, S)
    rhat <- rep(NA_real_, S)
    ess <- rep(NA_real_, S)
    
    for (j in 1:S) {
      # 8.1. Gerar dados usando o valor verdadeiro theta
      x <- rBell(N, theta)
      zeros <- rep(0, N)
      dados <- list(
        N = N,
        soma_x = sum(x),
        C = calcular_C_jeffreys(x),
        zero = 0
      )
      
      # 8.2. Usar tres cadeias com iniciais diferentes
      # Sementes do JAGS definidas explicitamente para reproducibilidade
      semente <- 100000 + 10000*match(theta, valores_theta) +
        1000*match(N, tamanhos) + 3*j
      iniciais <- list(
        list(theta = 1, .RNG.name = 'base::Mersenne-Twister', .RNG.seed = semente),
        list(theta = 3, .RNG.name = 'base::Mersenne-Twister', .RNG.seed = semente+1),
        list(theta = 6, .RNG.name = 'base::Mersenne-Twister', .RNG.seed = semente+2)
      )
      
      # 8.3. Ajustar o modelo
      ajuste <- jags(data = dados,
                     inits = iniciais,
                     parameters.to.save = c('theta'),
                     n.chains = 3,
                     n.iter = 20000,
                     n.burnin = 5000,
                     n.thin = 10,
                     model.file = 'belljeffreys.jags',
                     DIC = FALSE)
      
      # 8.4. Resumir a amostra a posteriori
      cadeias <- as.mcmc(ajuste)
      amostras <- as.numeric(ajuste$BUGSoutput$sims.list$theta)
      
      theta_c[j] <- mean(amostras)
      theta_inf[j] <- unname(quantile(amostras, 0.025))
      theta_sup[j] <- unname(quantile(amostras, 0.975))
      dp_post[j] <- sd(amostras)
      
      # Diagnosticos: Rhat (Gelman-Rubin) e ESS
      rhat[j] <- gelman.diag(cadeias, autoburnin = FALSE)$psrf[1, 1]
      ess[j] <- as.numeric(coda::effectiveSize(cadeias)[1])
      
      cat('theta =', theta, '| N =', N, '| replica =', j, 'de', S, '\n')
    }
    
    # 9. Medidas de desempenho no cenario
    vies <- mean(theta_c - theta)
    eqm <- mean((theta_c - theta)^2)
    rmse <- sqrt(eqm)
    pc <- mean(theta_inf <= theta & theta <= theta_sup)
    comprimento <- mean(theta_sup - theta_inf)
    
    linha <- data.frame(theta = theta, N = N,
                        media = mean(theta_c), vies = vies,
                        eqm = eqm, rmse = rmse, pc = pc,
                        dp_posterior = mean(dp_post),
                        comprimento = comprimento,
                        rhat_medio = mean(rhat),
                        prop_rhat_101 = mean(rhat < 1.01),
                        ess_medio = mean(ess))
    df <- rbind(df, linha)
    
    # Salva a tabela sempre que termina um cenario
    write.csv(df, 'resumo_simulacao_bayes_bell_jeffreys.csv', row.names = FALSE)
    print(round(linha, 4))
  }
}

# 10. Tabela final
print(round(df, 4))
write.csv(df, 'resumo_simulacao_bayes_bell_jeffreys.csv', row.names = FALSE)
