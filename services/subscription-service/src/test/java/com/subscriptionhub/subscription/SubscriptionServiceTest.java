package com.subscriptionhub.subscription;

import com.subscriptionhub.subscription.client.UserClient;
import com.subscriptionhub.subscription.client.UserDto;
import com.subscriptionhub.subscription.model.Periodicidade;
import com.subscriptionhub.subscription.model.Subscription;
import com.subscriptionhub.subscription.repository.SubscriptionRepository;
import com.subscriptionhub.subscription.service.SubscriptionService;
import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.mockito.Mockito;

import java.util.Date;
import java.util.Optional;

/**
 * TAREFA JIRA: SH-108 (EDS-49) — Testes Unitários do Subscription Service
 * RESPONSÁVEL: Integrante 2 (Fabrício Saraiva)
 */
public class SubscriptionServiceTest {

    private SubscriptionRepository repositoryMock;
    private UserClient userClientMock;
    private SubscriptionService service;

    @BeforeEach
    public void setup() {
        repositoryMock = Mockito.mock(SubscriptionRepository.class);
        userClientMock = Mockito.mock(UserClient.class);
        service = new SubscriptionService(repositoryMock, userClientMock);
    }

    @Test
    @DisplayName("UT-SS-01: Cadastro de assinatura com dados válidos e usuário existente")
    public void testCadastrarAssinaturaComSucesso() {
        Subscription nova = new Subscription(0, 1, "Disney+", 39.90, new Date(), "ATIVA", "Streaming", Periodicidade.MENSAL);
        Subscription salva = new Subscription(10, 1, "Disney+", 39.90, new Date(), "ATIVA", "Streaming", Periodicidade.MENSAL);

        Mockito.when(userClientMock.buscarUsuarioPorId(1)).thenReturn(Optional.of(new UserDto(1, "Joao Silva", "joao@email.com")));
        Mockito.when(repositoryMock.save(Mockito.any(Subscription.class))).thenReturn(salva);

        Subscription resultado = service.cadastrar(nova);

        Assertions.assertNotNull(resultado);
        Assertions.assertEquals(10, resultado.getId());
        Assertions.assertEquals("Disney+", resultado.getNomeServico());
        Assertions.assertEquals("ATIVA", resultado.getStatus());
        Mockito.verify(userClientMock, Mockito.times(1)).buscarUsuarioPorId(1);
        Mockito.verify(repositoryMock, Mockito.times(1)).save(Mockito.any(Subscription.class));
    }

    @Test
    @DisplayName("UT-SS-02: Cadastro com valor inválido (zero ou negativo) deve ser rejeitado")
    public void testCadastrarAssinaturaValorInvalido() {
        Subscription subInvalida = new Subscription(0, 1, "Netflix", -10.0, new Date(), "ATIVA", "Streaming", Periodicidade.MENSAL);

        Assertions.assertThrows(IllegalArgumentException.class, () -> {
            service.cadastrar(subInvalida);
        });

        Mockito.verify(repositoryMock, Mockito.never()).save(Mockito.any(Subscription.class));
    }

    @Test
    @DisplayName("UT-SS-03: Cadastro com usuário inexistente no User Service deve ser rejeitado")
    public void testCadastrarAssinaturaUsuarioInexistente() {
        Subscription sub = new Subscription(0, 999, "Spotify", 21.90, new Date(), "ATIVA", "Musica", Periodicidade.MENSAL);

        Mockito.when(userClientMock.buscarUsuarioPorId(999)).thenReturn(Optional.empty());

        Assertions.assertThrows(IllegalArgumentException.class, () -> {
            service.cadastrar(sub);
        });

        Mockito.verify(repositoryMock, Mockito.never()).save(Mockito.any(Subscription.class));
    }

    @Test
    @DisplayName("UT-SS-04: Cancelamento de assinatura ativa deve atualizar status para CANCELADA")
    public void testCancelarAssinatura() {
        Subscription ativa = new Subscription(5, 1, "Amazon Prime", 19.90, new Date(), "ATIVA", "Streaming", Periodicidade.MENSAL);
        Mockito.when(repositoryMock.findById(5)).thenReturn(Optional.of(ativa));
        Mockito.when(repositoryMock.save(Mockito.any(Subscription.class))).thenAnswer(invocation -> invocation.getArgument(0));

        Subscription cancelada = service.cancelar(5);

        Assertions.assertNotNull(cancelada);
        Assertions.assertEquals("CANCELADA", cancelada.getStatus());
        Mockito.verify(repositoryMock, Mockito.times(1)).save(ativa);
    }

    @Test
    @DisplayName("UT-SS-05: Atualizacao de assinatura existente deve persistir novos dados")
    public void testAtualizarAssinatura() {
        Subscription existente = new Subscription(7, 1, "Netflix", 39.90, new Date(), "ATIVA", "Streaming", Periodicidade.MENSAL);
        Subscription novosDados = new Subscription(7, 1, "Netflix 4K", 55.90, new Date(), "ATIVA", "Streaming", Periodicidade.MENSAL);

        Mockito.when(repositoryMock.findById(7)).thenReturn(Optional.of(existente));
        Mockito.when(repositoryMock.save(Mockito.any(Subscription.class))).thenAnswer(inv -> inv.getArgument(0));

        Subscription atualizada = service.atualizar(7, novosDados);

        Assertions.assertEquals("Netflix 4K", atualizada.getNomeServico());
        Assertions.assertEquals(55.90, atualizada.getValor());
        Mockito.verify(repositoryMock, Mockito.times(1)).save(existente);
    }

    @Test
    @DisplayName("UT-SS-06: Renovacao de assinatura anual deve avancar vencimento em 1 ano")
    public void testRenovarAssinaturaAnual() {
        java.util.Calendar cal = java.util.Calendar.getInstance();
        cal.set(2026, java.util.Calendar.DECEMBER, 1, 12, 0, 0);
        Date original = cal.getTime();
        Subscription sub = new Subscription(8, 1, "Google AI PRO", 999.90, original, "CANCELADA", "Cloud", Periodicidade.ANUAL);

        Mockito.when(repositoryMock.findById(8)).thenReturn(Optional.of(sub));
        Mockito.when(repositoryMock.save(Mockito.any(Subscription.class))).thenAnswer(inv -> inv.getArgument(0));

        Subscription renovada = service.renovar(8);

        java.util.Calendar esperada = java.util.Calendar.getInstance();
        esperada.setTime(renovada.getDataVencimento());
        Assertions.assertEquals(2027, esperada.get(java.util.Calendar.YEAR));
        Assertions.assertEquals("ATIVA", renovada.getStatus());
    }

    @Test
    @DisplayName("UT-SS-07: Exclusao de assinatura inexistente deve lancar excecao")
    public void testExcluirAssinaturaInexistente() {
        Mockito.when(repositoryMock.deleteById(999)).thenReturn(false);

        Assertions.assertThrows(IllegalArgumentException.class, () -> {
            service.excluir(999);
        });
    }
}
