-- ========================================
-- Projeto Altus - Dados de exemplo (seeds)
-- ========================================

INSERT INTO users (name, email, role) VALUES
('Ana Souza', 'ana@empresa.com', 'gestor'),
('Rafael Lima', 'rafael@empresa.com', 'rh'),
('Camila Torres', 'camila@gmail.com', 'candidato');

INSERT INTO jobs (title, description, status, gestor_id) VALUES
('Analista de Dados', 'Vaga para área de BI e relatórios', 'aberta', 1),
('Desenvolvedor Full Stack', 'Vaga para desenvolvimento web', 'aberta', 1);

INSERT INTO candidates (name, education, experience, keywords, validated) VALUES
('Camila Torres', 'Engenharia de Produção', '2 anos em análise de dados', 'Python, Power BI, SQL', TRUE);

INSERT INTO scores (candidate_id, job_id, score) VALUES
(1, 1, 87.5);
