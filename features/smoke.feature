@smoke
Feature: Verificação técnica da aplicação

  @smoke
  Scenario: Página principal responde
    When eu acesso a página principal
    Then a resposta tem status 200
