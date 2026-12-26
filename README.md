# Wifi-myproject

Laboratório pessoal de redes wireless e cibersegurança desenvolvido em Python, com recurso ao **Mininet-WiFi**. O objetivo é aprender a criar topologias IEEE 802.11, validar a conectividade e desenvolver ferramentas de monitorização e análise de segurança em ambientes virtuais autorizados.

## 1. Objetivos

- Aplicar conhecimentos de redes, Linux e programação Python.
- Criar e testar Access Points e estações wireless virtuais sem hardware adicional.
- Explorar endereçamento IP, ICMP, SSID, BSSID, canais, frequências e RSSI.
- Desenvolver ferramentas de monitorização e análise defensiva de redes wireless.
- Documentar a aprendizagem, os testes e os problemas de instalação através do Git e GitHub.

## 2. Ferramenta utilizada: Mininet-WiFi

O [Mininet-WiFi](https://github.com/intrig-unicamp/mininet-wifi) é um emulador open-source de redes wireless e SDN (Software-Defined Networking), desenvolvido a partir do Mininet. Permite criar Access Points e estações virtualizadas utilizando o sistema Linux e o módulo `mac80211_hwsim`.

| Componente | Função |
| --- | --- |
| [Mininet-WiFi](https://mininet-wifi.github.io/) | Emulação de topologias wireless |
| [Mininet](https://mininet.org/) | Emulação de redes e namespaces |
| [mac80211_hwsim](https://wireless.docs.kernel.org/en/latest/en/users/drivers/mac80211_hwsim.html) | Simulação de rádios IEEE 802.11 |
| [Open vSwitch](https://www.openvswitch.org/) | Switching virtual |
| OpenFlow | Comunicação entre controlador SDN e equipamentos de rede |
| Xvfb | Ecrã virtual para dependências gráficas em ambiente headless |
| Python | Criação de topologias e ferramentas de análise |

## 3. Arquitetura do laboratório

```text
Computador principal (Ubuntu)
    ├── Terminal SSH
    └── VirtualBox
         └── Ubuntu Server 24.04 LTS (wifi-lab)
              ├── OpenSSH Server
              ├── Python 3.12
              ├── Mininet-WiFi + Open vSwitch
              ├── Xvfb
              └── Wifi-myproject
                   └── GitHub
```

O Ubuntu Server foi escolhido para trabalhar através do terminal, sem instalar um ambiente Desktop completo. A rede wireless é simulada por software; não é necessário um adaptador Wi-Fi USB.

## 4. Configuração da máquina virtual

1. Criar uma máquina virtual no Oracle VirtualBox com Ubuntu Server 24.04 LTS (AMD64).
2. Durante a instalação, criar o utilizador `daniel` e atribuir o hostname `wifi-lab`.
3. Utilizar NAT no primeiro adaptador de rede para instalação e atualizações.
4. Concluir a instalação e iniciar sessão no terminal.

Recomendação para uma nova VM: 2 vCPU, 4 GB de RAM e disco de 30 GB ou superior. Ajustar aos recursos disponíveis no host.

Atualizar o sistema e verificar Python:

```bash
sudo apt update
sudo apt upgrade -y
python3 --version
```

Para configurar o teclado português, se necessário:

```bash
sudo dpkg-reconfigure keyboard-configuration
```

## 5. Acesso remoto por SSH

Instalar o servidor SSH na VM:

```bash
sudo apt install openssh-server -y
sudo systemctl status ssh.socket
```

No Ubuntu 24.04, o SSH pode usar ativação por socket: `ssh.service` pode estar inativo antes de receber uma ligação, enquanto `ssh.socket` está em escuta.

No VirtualBox, em **Network → Adapter 1 → NAT → Port Forwarding**, configurar:

| Name | Protocol | Host IP | Host Port | Guest IP | Guest Port |
| --- | --- | --- | --- | --- | --- |
| SSH | TCP | 127.0.0.1 | 2222 | (vazio) | 22 |

No computador principal:

```bash
ssh -p 2222 daniel@127.0.0.1
```

Verificar a identidade do servidor na primeira ligação e autenticar com a conta da VM. O encaminhamento limitado a `127.0.0.1` evita expor diretamente esta porta à rede local.

## 6. Configuração do Git e GitHub

Na VM:

```bash
sudo apt install git -y
git config --global user.name "Your Name"
git config --global user.email "YOUR_GITHUB_NOREPLY_EMAIL"
git config --global init.defaultBranch main
git config --global --list
```

Gerar uma chave SSH Ed25519 dedicada à VM (não substituir uma chave existente inadvertidamente):

```bash
ssh-keygen -t ed25519 -C "YOUR_GITHUB_NOREPLY_EMAIL"
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519
cat ~/.ssh/id_ed25519.pub
```

Adicionar apenas a chave pública em [GitHub → SSH and GPG keys](https://github.com/settings/keys), protegendo a chave privada com uma passphrase. Confirmar a [fingerprint oficial do GitHub](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints) antes da primeira ligação:

```bash
ssh -T git@github.com
```

A chave da VM é independente da chave do computador principal. Nunca publicar chaves privadas, passwords ou tokens. Revogar a chave da VM se esta for comprometida.

## 7. Instalação do Mininet-WiFi

Separar o código da ferramenta externa do código deste projeto:

```bash
mkdir -p ~/tools ~/projects
cd ~/tools
git clone https://github.com/intrig-unicamp/mininet-wifi.git
cd mininet-wifi
git remote -v
```

Consultar o [instalador oficial](https://github.com/intrig-unicamp/mininet-wifi/blob/master/util/install.sh) antes de conceder privilégios de administrador; idealmente criar um snapshot da VM antes da instalação.

```bash
sudo util/install.sh -Wlnfv
```

| Opção | Função |
| --- | --- |
| `-W` | Dependências wireless |
| `-l` | Wmediumd |
| `-n` | Mininet e Mininet-WiFi |
| `-f` | OpenFlow |
| `-v` | Open vSwitch |

### Resolução de problemas encontrados

**Erro `util/install.sh: command not found`:** inicialmente foi clonado o repositório pessoal em vez do repositório oficial. O instalador encontra-se no repositório `intrig-unicamp/mininet-wifi`, não no projeto pessoal.

**Erro `Cannot load backend 'TkAgg' ... headless`:** o Ubuntu Server não possui um ecrã gráfico disponível. Instalou-se o Xvfb e concluiu-se a instalação usando um ecrã virtual:

```bash
sudo apt install xvfb xauth python3-tk -y
cd ~/tools/mininet-wifi
sudo xvfb-run -a make install
sudo xvfb-run -a util/install.sh -fv
```

Estes comandos foram usados para recuperar uma instalação interrompida. Não é necessário refazer todas as etapas se o ambiente já funciona.

**Open vSwitch:** a mensagem de serviço `openvswitch-testcontroller.service not loaded` surgiu durante a instalação. Confirmou-se a presença de Open vSwitch 3.3.9 e o estado ativo do serviço principal:

```bash
ovs-vsctl --version
sudo systemctl status openvswitch-switch
```

**Erro `mn: error: no such option: --wifi`:** o comando global `mn` continuava a apontar para o Mininet convencional. A solução validada foi executar diretamente o binário do repositório Mininet-WiFi:

```bash
cd ~/tools/mininet-wifi
sudo xvfb-run -a env PYTHONPATH="$PWD" python3 bin/mn --wifi
```

O Xvfb permite executar o programa headless, mas não mostra uma interface gráfica visível. O comando global `mn` não foi corrigido; o projeto utiliza o caminho explícito para o código-fonte.

## 8. Validação da instalação

Na consola `mininet-wifi>` da topologia mínima:

```text
nodes
net
dump
sta1 ip addr
sta2 ip addr
sta1 iw dev sta1-wlan0 link
sta1 ping -c 4 sta2
pingall
exit
```

Resultados observados na topologia fornecida pelo Mininet-WiFi:

| Indicador | Resultado |
| --- | --- |
| Estações | sta1 e sta2 |
| Access Point e controlador | ap1, c0 |
| SSID | my-ssid |
| Frequência | 2412 MHz (canal 1) |
| Sinal | -36 dBm (simulado) |
| Latência média do ping de 4 pacotes | 0,202 ms |
| Perda de pacotes | 0% |

Os valores são resultados de uma emulação local, não medições de uma rede Wi-Fi física.

## 9. Estrutura deste projeto

```text
~/tools/mininet-wifi/               # Ferramenta externa
~/projects/Wifi-myproject/          # Repositório pessoal
    ├── README.md
    ├── .gitignore
    ├── topologies/
    │   ├── basic_topology.py
    │   ├── multiple_access_points.py
    │   └── configuration_drift.py
    ├── tools/
    │   ├── __init__.py
    │   └── wireless_monitor.py
    ├── detection/
    │   └── anomaly_detector.py
    ├── simulations/
    │   └── rogue_ap_simulation.py
    ├── tests/
    │   └── test_anomaly_detector.py
    └── reports/                    # Gerado localmente; ignorado pelo Git
```

O `.gitignore` exclui relatórios, cache Python, logs e ficheiros `.env`. As pastas vazias não são armazenadas pelo Git.

Para obter o projeto:

```bash
cd ~/projects
git clone git@github.com:zindade/Wifi-myproject.git
cd Wifi-myproject
```

## 10. V1 — Primeira topologia wireless em Python

Código: [`topologies/basic_topology.py`](topologies/basic_topology.py).

```text
                  Controller (c0)
                          |
                   Access Point (ap1)
                   SSID: Daniel-Lab
                   Canal: 6 / 2,4 GHz
                    /            \
                 sta1            sta2
           192.168.10.1/24  192.168.10.2/24
```

| Configuração | Valor |
| --- | --- |
| SSID | Daniel-Lab |
| Standard | IEEE 802.11g |
| Canal | 6 (2437 MHz) |
| Estações | sta1, sta2 |
| Sub-rede | 192.168.10.0/24 |
| Controlador SDN | c0 |

Esta topologia básica utiliza uma rede aberta e virtual, exclusivamente para aprendizagem.

O programa cria a rede com `Mininet_wifi()`, define as estações e o AP, configura os nós, estabelece as ligações e inicia a CLI. O bloco `try/finally` tenta garantir a limpeza dos recursos ao terminar.

Executar dentro da VM:

```bash
cd ~/projects/Wifi-myproject
sudo xvfb-run -a env PYTHONPATH="$HOME/tools/mininet-wifi" python3 topologies/basic_topology.py
```

Testar com `nodes`, `sta1 ip addr`, `sta1 iw dev sta1-wlan0 link` e `pingall`. A execução da CLI do script V1 foi confirmada; os valores esperados da topologia devem ser verificados em cada nova execução.

## 11. V2 — Multiple Access Points

Ficheiro: [`topologies/multiple_access_points.py`](topologies/multiple_access_points.py).

```text
                    Controller (c0)
                    /             \
                 ap1 ------------- ap2
             Lab-A (ch 1)     Lab-B (ch 11)
               /     \          /     \
             sta1   sta2      sta3   sta4
```

Os dois APs estão ligados por uma ligação Ethernet virtual (`TCLink`). As quatro estações utilizam uma única sub-rede IPv4 (`192.168.10.0/24`); SSIDs diferentes não implicam, por si só, segmentação IP.

| Estação | IPv4 | SSID | Canal | Frequência |
| --- | --- | --- | --- | --- |
| sta1 | 192.168.10.1/24 | Lab-A | 1 | 2412 MHz |
| sta2 | 192.168.10.2/24 | Lab-A | 1 | 2412 MHz |
| sta3 | 192.168.10.3/24 | Lab-B | 11 | 2462 MHz |
| sta4 | 192.168.10.4/24 | Lab-B | 11 | 2462 MHz |

Executar a topologia normal (inclui o monitor V3):

```bash
cd ~/projects/Wifi-myproject
sudo xvfb-run -a env PYTHONPATH="$HOME/tools/mininet-wifi:$PWD" python3 topologies/multiple_access_points.py
```

Na CLI do Mininet-WiFi, `pingall` permite verificar a conectividade entre as estações. O resultado observado foi **0% de perda de pacotes (12/12 recebidos)**. Existem 12 testes direcionais porque cada uma das quatro estações comunica com as outras três.

## 12. V3 — Wireless Monitoring e JSON Reporting

Ficheiro: [`tools/wireless_monitor.py`](tools/wireless_monitor.py).

O monitor consulta as interfaces das estações da topologia através de `iw`, interpreta a informação e devolve uma lista de dicionários Python. Cada amostra contém estação, interface, estado de associação, SSID, BSSID, frequência (MHz), sinal (dBm), bitrate (Mbit/s) e timestamp UTC.

Durante o desenvolvimento, todas as estações apareciam inicialmente como `Not connected`, apesar de associarem posteriormente aos APs. A espera fixa de três segundos não resolveu o problema. Foi implementado **polling com timeout**: uma consulta por segundo, até um máximo de 15 segundos por estação, utilizando `time.monotonic()`.

Exemplo ilustrativo de um registo de monitorização:

```json
{
    "station": "sta1",
    "interface": "sta1-wlan0",
    "status": "connected",
    "ssid": "Lab-A",
    "bssid": "02:00:00:00:04:00",
    "frequency": 2412.0,
    "signal": -36.0,
    "bitrate": 9.0,
    "timestamp": "2026-12-26T11:31:00+00:00"
}
```

Cada execução guarda uma nova lista JSON em `reports/wireless_<timestamp>.json`. Para consultar os relatórios após sair da CLI:

```bash
ls -lh reports/
```

O diretório de relatórios é ignorado pelo Git. As amostras são de rádios emulados e não representam medições numa rede física. O monitor atual recolhe uma amostra por estação durante o arranque, não efetua captura contínua.

## 13. V4 — Wireless Anomaly Detector

Ficheiro: [`detection/anomaly_detector.py`](detection/anomaly_detector.py).

O motor analisa o relatório mais recente e compara os dados recolhidos com uma baseline explícita de SSID, BSSID e frequência esperados para cada estação autorizada.

| Regra | Severidade |
| --- | --- |
| Estação desconhecida no relatório | HIGH |
| BSSID inesperado | HIGH |
| SSID inesperado | MEDIUM |
| Frequência inesperada | MEDIUM |
| Estação não associada | MEDIUM |
| Sinal abaixo de -75 dBm | LOW |

```bash
python3 detection/anomaly_detector.py
```

Não necessita de `sudo` ou de uma simulação ativa: analisa os ficheiros gerados anteriormente. No cenário normal, foram observados **0 alertas**.

Limitações: a baseline encontra-se definida no código; os BSSIDs emulados podem mudar entre topologias ou execuções e o limiar RSSI é didático. O detetor analisa apenas as estações presentes no relatório, não descobre por si só APs ou clientes desconhecidos no meio wireless. Um alerta não prova que ocorreu um ataque.

## 14. V5 — Testes automatizados

Ficheiro: [`tests/test_anomaly_detector.py`](tests/test_anomaly_detector.py).

```bash
python3 -m unittest discover -s tests -v
```

| Caso de teste | Resultado observado |
| --- | --- |
| Estação normal | PASS |
| BSSID inesperado | PASS |
| Estação desconhecida | PASS |
| SSID inesperado | PASS |
| Frequência inesperada | PASS |
| Estação desligada | PASS |
| Sinal fraco | PASS |

**7/7 testes unitários concluídos com sucesso**, conforme execução local documentada em 26/12/2026. Estes testes validam a lógica das regras com dados de teste, não a eficácia contra ataques reais.

## 15. V6 — Simulação de incidente sintético

Ficheiro: [`simulations/rogue_ap_simulation.py`](simulations/rogue_ap_simulation.py).

O simulador cria uma cópia em memória de um relatório normal e introduz uma associação inesperada fictícia na estação `sta1`. Os dados originais não são modificados. Antes de executar este cenário, gerar um novo relatório com `multiple_access_points.py` e sair da CLI, para que o relatório mais recente corresponda ao cenário normal.

```bash
python3 -m simulations.rogue_ap_simulation
```

Resultado observado:

```text
[HIGH] sta1: Unexpected BSSID
[MEDIUM] sta1: Unexpected frequency
Total alerts: 2
```

Este exercício testa o comportamento do detetor perante indicadores sintéticos de associação inesperada. Não transmite tramas, não cria um AP fraudulento funcional e não executa um ataque Evil Twin.

## 16. Teste de integração — Configuration Drift

Ficheiro: [`topologies/configuration_drift.py`](topologies/configuration_drift.py).

Num cenário separado da topologia normal, o AP `Lab-A` é configurado no canal 6 em vez do canal esperado 1. O AP `Lab-B` permanece no canal 11. O monitor recolhe o estado efetivo das associações no ambiente emulado e o analisador compara-o com a baseline original.

```bash
sudo xvfb-run -a env PYTHONPATH="$HOME/tools/mininet-wifi:$PWD" python3 topologies/configuration_drift.py
```

Sair da CLI com `exit` e analisar o relatório:

```bash
python3 detection/anomaly_detector.py
```

Resultado observado na VM:

```text
[MEDIUM] sta1: Unexpected frequency
[MEDIUM] sta2: Unexpected frequency
Total alerts: 2
```

Este teste valida a cadeia de integração com dados efetivamente medidos no emulador, ao contrário da simulação sintética. Trata-se de uma mudança controlada de configuração, não de um ataque.

## 17. Arquitetura de monitorização

```text
Mininet-WiFi (topologia normal ou experimental)
                       |
                Wireless Monitor
                       |
              Parser + JSON Reports
                       |
                 Anomaly Detector <--- Baseline
                       |
                   Alertas CLI

     Simulador sintético + testes unitários
                 ---> validação das regras
```

## 18. Roadmap

| Fase | Estado |
| --- | --- |
| Ambiente virtual, SSH e GitHub | Concluído |
| V1 — Topologia básica | Concluído |
| V2 — Multiple Access Points e conectividade | Concluído |
| V3 — Monitorização, parsing e relatórios JSON | Concluído |
| V4 — Detetor de anomalias por regras | Concluído |
| V5 — Sete testes unitários | Concluído |
| V6 — Incidente sintético | Concluído |
| Teste de integração de configuration drift | Concluído |
| Inventário de APs e baseline configurável | Planeado |
| Validação de autenticação e isolamento | Planeado |
| Monitorização contínua e Wireless IDS | Planeado |
| Correlação e Mini SIEM | Planeado |
| Interface gráfica e integração futura com Sentinel32 | Planeado |

## 19. Diário de desenvolvimento — 26/12/2026

- Evolução de uma topologia com um AP para uma rede com dois APs e quatro estações.
- Conectividade validada: 12/12 respostas, sem perda.
- Correção de um problema de temporização de associação através de polling e timeout.
- Implementação de relatórios JSON com timestamps UTC e de regras de deteção.
- Testes unitários: 7/7.
- Cenário normal: 0 alertas; cenário sintético: 2 alertas; configuração experimental com mudança de canal: 2 alertas.

Os resultados foram registados a partir das execuções na VM do autor. Não constituem uma avaliação independente nem uma garantia de segurança.

## 20. Segurança e boas práticas

Executar apenas em ambientes próprios e autorizados. Utilizar uma VM dedicada, evitar pastas partilhadas e credenciais desnecessárias, guardar snapshots e rever scripts antes de executá-los com `sudo`. O modo NAT não substitui o isolamento de uma rede de testes: experiências de segurança devem permanecer em redes virtuais isoladas, sem acesso não necessário a outras redes.

## 21. Recursos de aprendizagem

- [Repositório oficial Mininet-WiFi](https://github.com/intrig-unicamp/mininet-wifi)
- [Documentação de instalação](https://mininet-wifi.github.io/get-started/)
- [Documentação de utilização](https://mininet-wifi.github.io/usage/)
- [Exemplos Python](https://github.com/intrig-unicamp/mininet-wifi/tree/master/examples)
- [Livro gratuito sobre Mininet-WiFi](https://github.com/ramonfontes/mn-wifi-ebook/)
- [Documentação do módulo mac80211_hwsim](https://wireless.docs.kernel.org/en/latest/en/users/drivers/mac80211_hwsim.html)

---

Projeto pessoal de Daniel Silva — aprendizagem prática de Python, redes e cibersegurança.