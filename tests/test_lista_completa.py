"""
Suíte completa com os 335 casos da Lista de Limites (docs/Lista_limites_atualizada.docx),
validação numérica independente em alta precisão (mpmath) e testes específicos
para cada um dos requisitos 1 a 5.
"""

from unittest.mock import patch
import mpmath as mp
import pytest
import sympy as sp

from src.engine import build_request, calculate_limit

# (id, funcao, variavel, ponto, resultado_esperado)
LISTA_335_CASES: list[tuple[str, str, str, str, str]] = [
    ('S01_1', '(x + 5) / (x^2 + 1)', 'x', '1', '3'),
    ('S01_2', '(x^2 + x + 2) / (x - 2)', 'x', '2', 'Não existe'),
    ('S01_3', '3x + 4', 'x', '4', '16'),
    ('S01_4', 'cos(x) / (sin(x) + 1)', 'x', '0', '1'),
    ('S01_5', 'sin(2x) + cos(23x)', 'x', 'pi', '-1'),
    ('S01_6', 'e^(x + 1) + 2', 'x', '0', '2 + e'),
    ('S01_7', 'ln(x) + 4x', 'x', '4', 'ln(4) + 16'),
    ('S01_8', 'e^x + ln(x)', 'x', 'e', '1 + exp(e)'),
    ('S02_9', '(x^2 - 3x + 2) / (4x^2 - 7x + 3)', 'x', '1', '-1'),
    ('S02_10', '(1/(x + 2) - 1/2) / x', 'x', '0', '-1/4'),
    ('S02_11', '(3x^2 - 1/3) / (x + 1/3)', 'x', '1/3', '0'),
    ('S02_12', '(x - 2)(x + 3) / (4 - x^2)', 'x', '2', '-5/4'),
    ('S02_13', '(x^2 + 6x - 7) / (x^2 - 5x + 4)', 'x', '1', '-8/3'),
    ('S02_14', '(x^2 + 3x + 2) / (x^2 - 2x - 3)', 'x', '-1', '-1/4'),
    ('S02_15', '(x^2 - 4) / (x^2 - 2x)', 'x', '2', '2'),
    ('S02_16', '((x + 2)^2 - 4) / x', 'x', '0', '4'),
    ('S02_17', '((x + 3)^2 - 16) / (x^2 - 1)', 'x', '1', '4'),
    ('S02_18', '(4x^2 - 9) / (2x + 3)', 'x', '1/2', '-2'),
    ('S02_19', '(1/x^2 - 1/4) / (x - 2)', 'x', '2', '-1/4'),
    ('S02_20', '(2x^2 - x) / (2x^2 - 3x + 1)', 'x', '1/2', '-1'),
    ('S02_21', '(x - a)^2 / (x^2 - a^2)', 'x', 'a', '0 (supondo a ≠ 0)'),
    ('S02_22', '(x^2 - 4) / (x^2 - 3x + 2)', 'x', '2', '4'),
    ('S02_23', '(x^2 - 7x + 10) / (x^2 - 25)', 'x', '2', '0'),
    ('S02_24', '(x^2 - x - 2) / (x^2 - 1)', 'x', '1', 'Não existe'),
    ('S02_25', '(x^2 - 1) / (2x^2 + 3x + 1)', 'x', '-1', '2'),
    ('S02_26', '(x^2 - 9) / (x^2 - 2x - 3)', 'x', '3', '3/2'),
    ('S02_27', '(2x^2 + x - 6) / (2x^2 - 7x + 6)', 'x', '5', '7/3'),
    ('S02_28', '(x - 3) / (1/x^2 - 1/9)', 'x', '3', '-27/2'),
    ('S02_29', '((3x + 2)^2 - 4(x + 1)^2) / (6x)', 'x', '0', '2/3'),
    ('S02_30', '(3(x - 1) + 4(x - 1)^2) / (2(x - 1) + 5(x - 1)^2)', 'x', '1', '3/2'),
    ('S02_31', '(x^2 + 6x - 7) / (x^2 - 5x + 4)', 'x', '4', 'Não existe'),
    ('S02_32', '(1 - x^2) / (x^2 + 2 - 3x)', 'x', '1', '2'),
    ('S02_33', '(3x^3 - 5x^2 + x + 1) / (7x^3 - 2x^2 - 4x - 1)', 'x', '4', '39/133'),
    ('S02_34', '(x^3 - 4x - 3) / (x^3 + x^2 - x - 1)', 'x', '-1', 'Não existe'),
    ('S02_35', '((x + 1)^3 - 1) / x', 'x', '0', '3'),
    ('S02_36', '(2x) / (8 - (x + 2)^3)', 'x', '0', '-1/6'),
    ('S02_37', '((x + 3)^2 - 1) / (2x + 4)', 'x', '2', '3'),
    ('S02_38', '(x^2 + 2x) / ((x - 2)^2 + 8)', 'x', '0', '0'),
    ('S02_39', '(x^3 - 4x) / (x^2 - 5x - 2)', 'x', '1', '1/2'),
    ('S02_40', '(4 - 2x) / (x^2 - 8)', 'x', '2', '0'),
    ('S02_41', '(x^2(x - 1) + x^2 + x - 2) / (1 - x^3)', 'x', '1', '-4/3'),
    ('S02_42', '(1 - x^2) / (x^3 - x^2 + x - 1)', 'x', '1', '-1'),
    ('S02_43', '(x^2 - 2x + 1) / (x^2 - x)', 'x', '1', '0'),
    ('S02_44', '((x + 2)^3 - 8) / (2x)', 'x', '0', '6'),
    ('S02_45', '(x^3 - a*x^2) / (x - a)', 'x', 'a', 'a^2'),
    ('S02_46', '(x^3 - 3x^2 + 3x - 1) / (x^3 - x)', 'x', '1', '0'),
    ('S02_47', '(x^2 - 5x - 12) / (x - 3)', 'x', '3', 'Não existe'),
    ('S02_48', '(x^3 + 64) / (x + 4)', 'x', '4', '16'),
    ('S02_49', '(x^2 - x^2 + 2x - 8) / (x - 2)', 'x', '2', 'Não existe'),
    ('S02_50', '(x^3 - x^2 + x - 1) / (x - 1)', 'x', '1', '2'),
    ('S02_51', '(x^3 + 3x - 4) / (x^3 - 1)', 'x', '1', '2'),
    ('S02_52', '(25 - x^2) / (x^3 + 125)', 'x', '5', '0'),
    ('S02_53', '(x(x + 1)^2 - x - 3) / (1 - x^2)', 'x', '1', '-7/2'),
    ('S02_54', '(x^2 - 4x + 3) / (x^3 - x^2 + 2x - 2)', 'x', '1', '-2/3'),
    ('S02_55', '(x^3 + 3x^2 + 2x) / (x^2 - x - 6)', 'x', '-2', '-2/5'),
    ('S02_56', '(8x^3 - 1) / (6x^2 - 5x + 1)', 'x', '1/2', '6'),
    ('S02_57', '(x^2(x - 2) + x^2 + x - 1) / (1 - x)', 'x', '1', '-2'),
    ('S02_58', '(x(x + 1)^2 - 7x - 4) / (2 - x)', 'x', '2', '-14'),
    ('S02_59', '(x^3 + 3x - 4) / (x^2 - 1)', 'x', '1', '3'),
    ('S02_60', '(-5x^2 + x + 4) / (2x^3 - 2)', 'x', '1', '-3/2'),
    ('S03_61', '(4x^4 - x^2 - 2x - 1) / (3x^4 - x^3 + x - 3)', 'x', '4', '333/235'),
    ('S03_62', '(4x^4 - 5x^2 - 2x - 1) / (1 - x^2)', 'x', '-1', '-4'),
    ('S03_63', '(x^4 - 2x^2 + 1) / (x^2 - 8x + 7)', 'x', '1', '0'),
    ('S03_64', '(x^4 - 10x - 51) / (x^4 - 10x^2 + x + 6)', 'x', '3', '2'),
    ('S03_65', '(x^4 - x^3 - x^2 - 4x + 4) / (x^4 - 16)', 'x', '2', '3/8'),
    ('S03_66', '(x^4 - 5x^2 + 6) / (x^4 + x^2 - 12)', 'x', '-3', '7/13'),
    ('S03_67', '(3x^2 - 4x^2 + 1) / (x - 1)^2', 'x', '1', 'Não existe'),
    ('S03_68', '(4x^6 + 3x^4 - x^3 - 6) / (x^3 + 4x^2 + 2x - 1)', 'x', '1', '0'),
    ('S03_69', '(2x^5 + 3x^2 - 7x + 2) / (1 - x + 3x^2 - 3x^3)', 'x', '1', '-9/4'),
    ('S03_70', '(4x^5 + 3x^4 - x^2 - 6) / (x^3 + 4x^2 + 2x - 1)', 'x', '1', '0'),
    ('S03_71', '(x^7 - 3x + 2) / (x^5 + x - 2)', 'x', '1', '2/3'),
    ('S03_72', '(x^5 + x^7 - x - 1) / (1 - 3x + 5x^2 - 3x^3)', 'x', '1', '-11/2'),
    ('S04_73', '(x^2 - 1) / (x - 1)', 'x', '1', '2'),
    ('S04_74', '(x^3 - 1) / (x^2 - 1)', 'x', '1', '3/2'),
    ('S04_75', '(1 - x^4) / (x^5 - 1)', 'x', '1', '-4/5'),
    ('S04_76', '(x^7 - 1) / (x^5 - 1)', 'x', '1', '7/5'),
    ('S04_77', '(x^2021 - 2021x - 2020) / (x + 1)', 'x', '1', '-2020'),
    ('S04_78', '(x^8 - 3x + 2) / (x^6 + 5x - 6)', 'x', '1', '5/11'),
    ('S04_79', '(x^7 + 1) / (x^5 + 1)', 'x', '1', '1'),
    ('S04_80', '(x^2014 - 9x + 8) / (x^2017 - 9x + 10)', 'x', '1', '0'),
    ('S04_81', '(x^2019 - 7x - 6) / (x^2019 + 5x + 6)', 'x', '1', '-1'),
    ('S04_82', '(x^50 - 7x + 6) / (x^20 + 3x - 4)', 'x', '1', '43/23'),
    ('S04_83', '(x^3 + 1) / (x + 1)', 'x', '1', '1'),
    ('S04_84', '(x^5 + 1) / (x^3 + 1)', 'x', '1', '1'),
    ('S04_85', '(x^2020 - 2021x - 2022) / (x^3 + 1)', 'x', '-1', '-1347'),
    ('S04_86', '(x^2021 - 168x + 167) / (x^168 - 1)', 'x', '-1', 'Não existe'),
    ('S04_87', '(x^2022 - 2^2022) / (x - 2)', 'x', '2', '486858086855641430333595578852971217513218340263997828311976480889729057928851808503603497550631545659740177668512447144218606863933001774953814179639506552144256487762053415905825047577082191109222386366222684257147266463155874214762722155097118144419164120501409536575665164386451505608889989190016591843406191334977070900608785592156898673762375026519818776856611095690483860385838946366398206910277650728969707837095334198900042966231360495229842339262051185828009606409708250046255198565809839487490728595093547129814796197985185408938465952027137892637172069533511923704988017408096888986582830071460921344'),
    ('S04_88', '(x^2021 - 3^2021) / (x^3 - 27)', 'x', '3', '456180884646314541780340725224364910823865970372287273891556310410798436065714990252407788123082022893824320583878671435005471367364418851819248330708840465335335849550115504983065781305670923588904549832252581323080210417523188926442640773227086934114221269791918563840582140121745303915352353450007251198182827164221752497333576065533383123988245862884937012946917215212949202496391663305935976617845123782935316462205558568020162301673520328812496463617548043936472530357920042537809491757105307011966262877437205262778956948774905341506457365320162545093674152628076991505157683233250458124612301053228004087861808868296705224185921750834110629427695868850953205926806262452344344660807677839591597018574763675157687321043458349080316887372948356536457006442559144927439567196520984965295085805323295996451348314162222263799225167831572032012785044394331420680523096329097674953383884474343585877265823911281415687504063845945658620609547489305742972338068389423'),
    ('S04_89', '(x^2030 + 2020x - 2021) / (x^2020 - 1)', 'x', '1', '405/202'),
    ('S04_90', '((x + 1)^n - (1 + n*x)) / ((x + 1)^n - (1 + m*x))', 'x', '0', '0 (supondo n ≠ m)'),
    ('S04_91', '((1 - a*x)^n - 1) / x', 'x', '0', '-a*n'),
    ('S04_92', '(x^r - 1) / (x - 1)', 'x', '1', 'r'),
    ('S04_93', '(soma(x^k, k, 1, 2030) - 2020) / (x - 1)', 'x', '1', 'Não existe'),
    ('S04_94', '(x^(n + 1) - n*x - n + 1) / (x - 1)', 'x', '1', 'Depende de n'),
    ('S04_95', '(x^r - 4x + 3) / (x^r - 6x + 5)', 'x', '1', '(r - 4)/(r - 6)'),
    ('S04_96', '((x + a)^n - a^n) / ((x + b)^n - b^n)', 'x', '0', 'a^(n - 1)*b^(1 - n) (supondo n ≠ 0)'),
    ('S04_97', '(x^r - a^r - n*a^(n - 1)*(x - a)) / (x - a)^2', 'x', 'a', 'Depende de a, n, r'),
    ('S04_98', '(soma(x^k, k, 1, r) - n) / (soma(x^k, k, 1, r) - m)', 'x', '1', '(n - r)/(m - r)'),
    ('S04_99', '(x^r - 1) / (x^r - 1)', 'x', '1', '1 (supondo r ≠ 0)'),
    ('S04_100', '(x^n - a^n) / (x - a)', 'x', 'a', 'a^(n - 1)*n'),
    ('S05_101', '(1 - sqrt(1 + x)) / x', 'x', '0', '-1/2'),
    ('S05_102', '(x^2 - 5) / (x - sqrt(5))', 'x', '5', 'sqrt(5) + 5'),
    ('S05_103', '(sqrt(6x + 4) - 4) / (x^2 - 4)', 'x', '2', '3/16'),
    ('S05_104', '(sqrt(3x^2 + 1) - 2) / (x^4 - 1)', 'x', '1', '3/8'),
    ('S05_105', '(x^3 - 8) / (sqrt(x + 2) - 2)', 'x', '2', '48'),
    ('S05_106', '(sqrt(x^2 + x + 4) - 2) / (x^3 + 1)', 'x', '1', '-1 + sqrt(6)/2'),
    ('S05_107', '(sqrt(x + 6) - 3) / (x^3 - 27)', 'x', '3', '1/162'),
    ('S05_108', '(2*sqrt(2) - sqrt(x^2 + 2x)) / (x^3 - 8)', 'x', '2', '-sqrt(2)/16'),
    ('S05_109', '(sqrt(x^2 + 1) - 3) / (x^2 - 2x)', 'x', '2', 'Não existe'),
    ('S05_110', '(sqrt(2x^2 - 2x + 1) - x) / (x - 1)^2', 'x', '1', '1/2'),
    ('S05_111', '(x - sqrt(x)) / (1 - x)', 'x', '1', '-1/2'),
    ('S05_112', '(3 - sqrt(x^2 - x + 3)) / (x^3 - 27)', 'x', '3', '-5/162'),
    ('S05_113', '(5 - sqrt(x^2 + x + 25)) / (x^2 - 4x)', 'x', '0', '1/40'),
    ('S05_114', '(x - sqrt(2x + 3)) / (x - 3)', 'x', '3', '2/3'),
    ('S05_115', '(sqrt(2x) - 2) / (x^3 - 8)', 'x', '2', '1/24'),
    ('S05_116', '(x - 1)^2 / (x - sqrt(2x - 1))', 'x', '1', '2'),
    ('S05_117', '(sqrt(1 + x) - 1) / x', 'x', '0', '1/2'),
    ('S05_118', '(sqrt(x^2 + x + 4) - 4) / (x^2 - 9)', 'x', '3', '7/48'),
    ('S05_119', '(2*sqrt(x) - 6) / (x - 9)', 'x', '9', '1/3'),
    ('S05_120', '(sqrt(a) - sqrt(a - x)) / x', 'x', '0', '1/(2*sqrt(a))'),
    ('S05_121', 'x / (1 - sqrt(1 - x))', 'x', '0', '2'),
    ('S05_122', '(x - sqrt(3x - 2)) / (4 - x^2)', 'x', '2', '-1/16'),
    ('S05_123', '(1 + 2*sqrt(x)) / (1 + x)', 'x', '1', '3/2'),
    ('S05_124', '(x + 1) / sqrt(x^2 + 2x + 1)', 'x', '-1', 'Não existe'),
    ('S05_125', '(2x^2 - 2) / (sqrt(x^2 + 1) - sqrt(2))', 'x', '1', '4*sqrt(2)'),
    ('S05_126', '(x^2 - 1) / sqrt(x^2 - 2x + 1)', 'x', '1', 'Não existe'),
    ('S05_127', '(x^2 - 2) / (2 - sqrt(2x^2))', 'x', '0', '-1'),
    ('S05_128', '(x^3 + 1) / (sqrt(2x^2 - 1) - 1)', 'x', '1', 'Não existe'),
    ('S05_129', '(x^2 - 3) / (sqrt(x^2 - 1) - sqrt(2))', 'x', '2', 'sqrt(2) + sqrt(3)'),
    ('S05_130', '(x - 3) / (3 - sqrt(x^2 + x - 3))', 'x', '3', '-6/7'),
    ('S05_131', '(sqrt(x) - 1) / (x - 1)', 'x', '1', '1/2'),
    ('S05_132', '(sqrt(x) - 1) / (x - 1)', 'x', '1', '1/2'),
    ('S06_1', '(x^2 + x - 1) / (x + 4)', 'x', 'oo', '+∞'),
    ('S06_2', '(x^2 - 1) / (2x - 1)', 'x', '-oo', '-∞'),
    ('S06_3', '(x^2 - x + 2) / (x + 6)', 'x', '+-oo', '±∞'),
    ('S06_4', '(x - 1) / (x^2 + 4)', 'x', '+-oo', '0'),
    ('S06_5', '(x^2 + x - 1) / (x^2 - x - 3)', 'x', '-oo', '1'),
    ('S06_6', '(x^2 + 1) / x', 'x', '+-oo', '±∞'),
    ('S06_7', '(x^2 - 5x + 7) / (x - 2)', 'x', '+-oo', '±∞'),
    ('S06_8', '(x^2 + 2x + 3) / (x + 1)', 'x', '+-oo', '±∞'),
    ('S06_9', '(2x^3 - 9x^2 + 4) / (x^3 + x - 12)', 'x', '+-oo', '2'),
    ('S06_10', '(3x^2 - 18x + 25) / (x^2 - 6x + 8)', 'x', '+-oo', '3'),
    ('S06_11', '(x^2 - 1) / (x + 2)^2', 'x', '+-oo', '1'),
    ('S06_12', '(x + 1)^2 / (x^3 + 3x - 1)', 'x', '+-oo', '0'),
    ('S06_13', '(2x^2 + 3x + 2) / (x - 2)^2', 'x', '+-oo', '2'),
    ('S06_14', '(2x + 1)(3x + 1)(4x + 1) / (5x^3 - x^2 + x - 2)', 'x', '+-oo', '24/5'),
    ('S06_15', '((2x + 1)^4 - (2x - 1)^4) / (4x^4 + 1)', 'x', '+-oo', '0'),
    ('S06_16', '(2x - 1)(4 - x)^4 / ((3x - 1)^2 * (1 + 4x)^3)', 'x', '+-oo', '1/288'),
    ('S06_17', '((2x + 1)^4 - (x - 1)^4) / ((2x + 1)^4 + (x - 1)^4)', 'x', '+-oo', '15/17'),
    ('S06_18', '(3x + 2)^5 / ((1 - 2x)^2 * (x + 1)^3)', 'x', '+-oo', '243/4'),
    ('S07_1', 'sqrt(x^2 + 3x + 4) / (x + 1)', 'x', 'oo', '1'),
    ('S07_2', 'sqrt(x^2 + 3x + 1) / (2*sqrt(x^2 - 4x - 1))', 'x', 'oo', '1/2'),
    ('S07_3', '(sqrt(9x^2 + 3) - 3x + 7) / (2x + 1)', 'x', 'oo', '0'),
    ('S07_4', '(x + 1) / sqrt(x^2 - 3x + 2)', 'x', '+-oo', '±1'),
    ('S07_5', '(sqrt(9x^2 + x - 1) - x - 1) / (x + 3)', 'x', '+-oo', '-∞: -4 | +∞: 2'),
    ('S07_6', '(sqrt(x^2 + 1) - 7x - 2) / sqrt(x^2 - 3x)', 'x', '+-oo', '-∞: 8 | +∞: -6'),
    ('S07_7', '(sqrt(9x^2 + 7x - 1) - sqrt(4x^2 + x + 6)) / sqrt(16x^2 - x + 4)', 'x', 'oo', '1/4'),
    ('S07_8', 'sqrt(16x + 1) / (sqrt(9x + 1) - sqrt(4x + 1))', 'x', 'oo', '4'),
    ('S07_9', 'sqrt(x + sqrt(x + sqrt(x))) / sqrt(x + 1)', 'x', 'oo', '1'),
    ('S07_10', 'cbrt(x^4 - 3) / cbrt(8x^3 - 3)', 'x', '+-oo', '±∞'),
    ('S07_11', 'x / cbrt(8x^2 + 2)', 'x', '+-oo', '±∞'),
    ('S07_12', '(sqrt(27x^2 - 3x + 1) - 9x) / (5x + 2)', 'x', '+-oo', '-∞: -9/5 - 3*sqrt(3)/5 | +∞: -9/5 + 3*sqrt(3)/5'),
    ('S07_13', '(sqrt(16x^4 - 3x - 1) - 3x + 1) / sqrt(4x^2 - x + 3)', 'x', 'oo', '+∞'),
    ('S08_1', 'sqrt(x^2 + 1) - sqrt(x^2 - 1)', 'x', 'oo', '0'),
    ('S08_2', 'sqrt(x^2 + a) - sqrt(x)', 'x', 'oo', '+∞'),
    ('S08_3', 'sqrt(x^2 + 2x + 3) - (x + 1)', 'x', 'oo', '0'),
    ('S08_4', 'sqrt(x^2 + x + 1) - x', 'x', 'oo', '1/2'),
    ('S08_5', 'x * (sqrt(x^2 + 1) - x)', 'x', 'oo', '1/2'),
    ('S08_6', 'sqrt(x^2 - 2x) - sqrt(x^2 - 2)', 'x', 'oo', '-1'),
    ('S08_7', 'x * (sqrt(x^2 + 1) - sqrt(x^2 - 2))', 'x', 'oo', '3/2'),
    ('S08_8', 'sqrt(x^2 + x + 1) - sqrt(x^2 + 3x - 1)', 'x', '+-oo', '-∞: 1 | +∞: -1'),
    ('S08_9', 'cbrt(x^3 + x^2 + 1) - x', 'x', 'oo', '1/3'),
    ('S08_10', 'x - cbrt(27x^3 - 2x - 1)', 'x', 'oo', '-∞'),
    ('S08_11', 'sqrt(4x^2 + x + 2) - cbrt(8x^3 + x + 1)', 'x', 'oo', '1/4'),
    ('S08_12', 'sqrt(16x^2 + 7x + 1) - sqrt(x^2 + 5x + 2) - sqrt(9x^2 + 4x + 3)', 'x', 'oo', '-55/24'),
    ('S08_13', 'sqrt(x^2 + x) + sqrt(x^2 + 2x) + sqrt(x^2 + 3x) - sqrt(9x^2 + 4x)', 'x', 'oo', '7/3'),
    ('S09_1', 'sin(3x) / (-2x)', 'x', '0', '-3/2'),
    ('S09_2', 'sin(-3x) / (4x)', 'x', '0', '-3/4'),
    ('S09_3', '(-3x) / sin(5x)', 'x', '0', '-3/5'),
    ('S09_4', 'sin(3x) / (-x)', 'x', '0', '-3'),
    ('S09_5', '(5*sin(5x)) / x', 'x', '0', '25'),
    ('S09_6', 'sin(2020x) / sin(2021x)', 'x', '0', '2020/2021'),
    ('S09_7', '(sin(3x) + sin(4x)) / (4x)', 'x', '0', '7/4'),
    ('S09_8', '(sin(x) + 3x) / (x - sin(6x))', 'x', '0', '-4/5'),
    ('S09_9', '(sin(4x) - sin(6x)) / (sin(4x) + sin(6x))', 'x', '0', '-1/5'),
    ('S09_10', 'x / (sin(2x) + sin(6x))', 'x', '0', '1/8'),
    ('S09_11', '(x^2 + x) / (2x + sin(x))', 'x', '0', '1/3'),
    ('S09_12', '(sin(x) + sin(2x) + sin(3x)) / x', 'x', '0', '6'),
    ('S09_13', '(sin(x) + sin(3x) + sin(6x)) / (x + sin(x))', 'x', '0', '5'),
    ('S09_14', '(sin(5x)*sin(3x)*sin(x)) / (45x^3)', 'x', '0', '1/3'),
    ('S09_15', 'x^2 / sin^2(2x)', 'x', '0', '1/4'),
    ('S09_16', 'x^3 / (sin(x)*sin(2x)*sin(3x))', 'x', '0', '1/6'),
    ('S09_17', '(sin(x)*sin(2x)*sin(3x)*sin(4x)) / x^4', 'x', '0', '24'),
    ('S09_18', 'sin^3(3x) / (3x^2)', 'x', '0', '0'),
    ('S09_19', '(x^2 + x*sin(x)) / sin^2(3x)', 'x', '0', '2/9'),
    ('S09_20', '(3x^2 - 5*sin^2(2x)) / (3x^2 + 5*sin^2(3x))', 'x', '0', '-17/48'),
    ('S09_21', 'x^2 / sin^2(x/2)', 'x', '0', '4'),
    ('S09_22', 'sin^4(1/4 x) / x^2', 'x', '0', '0'),
    ('S09_23', '(2x^3) / sin(x)', 'x', '0', '0'),
    ('S09_24', 'sin^2(4x) / (5x)', 'x', '0', '0'),
    ('S09_25', 'x^3 / sin^2(2x)', 'x', '0', '0'),
    ('S09_26', 'sin^3(3x) / (-2x^3)', 'x', '0', '-27/2'),
    ('S09_27', '(x^3 + x*sin^2(x)) / sin^3(2x)', 'x', '0', '1/4'),
    ('S09_28', '(x*tan^2(4x) + sin^3(x)) / (5x^3)', 'x', '0', '17/5'),
    ('S09_29', 'sin(a*x) / sin(b*x)', 'x', '0', 'a/b'),
    ('S09_30', '(tan(3x) + sin(3x)) / (2x + tan(4x))', 'x', '0', '1'),
    ('S09_31', '(3x^4) / sin^4(x/3)', 'x', '0', '243'),
    ('S09_32', 'tan(n*x) / sin(n*x)', 'x', '0', '1 (supondo n ≠ 0)'),
    ('S09_33', '(tan(x) - sin(x)) / x', 'x', '0', '0'),
    ('S09_34', 'sin^3(sqrt(x)) / x', 'x', '0', '0 (somente pela direita)'),
    ('S09_35', '(tan(x) + 2*sin(2x)) / sin(a*x)', 'x', '0', '5/a'),
    ('S09_36', '(tan(x) - sin(x)) / x^3', 'x', '0', '1/2'),
    ('S10_1', '(1 - cos(4x)) / x^2', 'x', '0', '8'),
    ('S10_2', '(cos(5x) - 1) / x^2', 'x', '0', '-25/2'),
    ('S10_3', 'x^2 / (1 - cos(3x))', 'x', '0', '2/9'),
    ('S10_4', 'x^2 / (2 - 2*cos(x/2))', 'x', '0', '4'),
    ('S10_5', '(cos(x/4) - 1) / x^2', 'x', '0', '-1/32'),
    ('S10_6', '(1 - cos(a*x)) / x^2', 'x', '0', 'a^2/2'),
    ('S10_7', '(3*cos^2(x) - cos(x) - 2) / (1 - cos^2(x))', 'x', '0', '-5/2'),
    ('S10_8', '(1 - cos(sqrt(x))) / x', 'x', '0', '1/2 (somente pela direita)'),
    ('S10_9', '(cos^3(x) - 1) / x^2', 'x', '0', '-3/2'),
    ('S10_10', '(cos^3(x) - 1) / (1 - cos^2(x))', 'x', '0', '-3/2'),
    ('S10_11', '(1 - cos(x)*cos(2x)*cos(3x)) / x^2', 'x', '0', '7'),
    ('S10_12', '(cos(2x) - cos(4x)) / x^2', 'x', '0', '6'),
    ('S10_13', '(1 - cos(2x))(1 - cos(5x)) / x^4', 'x', '0', '25'),
    ('S10_14', '(1 - cos(x)*cos(2x)) / x^2', 'x', '0', '5/2'),
    ('S10_15', '(1 - cos^4(x)) / x^2', 'x', '0', '2'),
    ('S11_1', '(sin(x) + sin(2x) + sin(3x)) / (sin(4x) + sin(5x) + sin(6x))', 'x', '0', '2/5'),
    ('S11_2', '(1 - cos(m*x) + sin(n*x)) / (1 - sin(m*x) - cos(n*x))', 'x', '0', '-n/m'),
    ('S11_3', 'sin(sin(sin(x))) / x', 'x', '0', '1'),
    ('S11_4', '(sin(x) - sin(x)*cos(x)) / tan^3(x)', 'x', '0', '1/2'),
    ('S11_5', '(1 - cos(a*x)) / (1 - cos(b*x))', 'x', '0', 'a^2/b^2'),
    ('S11_6', '(1 + sin^2(x) - cos(2x)) / tan^2(x)', 'x', '0', '3'),
    ('S11_7', '(cos(x) - cos(2x)) / (sin(x) - sin(2x))', 'x', '0', '0'),
    ('S11_8', '(x*sin(20x)) / (1 - cos^3(3x))', 'x', '0', '40/27'),
    ('S11_9', '(1 - cos^2(2020x)) / (-3x*sin(2020x))', 'x', '0', '-2020/3'),
    ('S11_10', '(1 + x*sin(3x) - cos(4x)) / sin^2(x)', 'x', '0', '11'),
    ('S11_11', '(1 - cos(1 - cos(x))) / sin^4(x)', 'x', '0', '1/8'),
    ('S11_12', '(cos(2x) - cos(4x)) / (1 - cos(2x)*cos(4x))', 'x', '0', '3/5'),
    ('S11_13', 'sin(2019x + 2020x) / sin(2021x + 2022x)', 'x', '0', '4039/4043'),
    ('S11_14', '(1 + 5*sin(4x) - cos(4x)) / (x + sin(3x))', 'x', '0', '5'),
    ('S11_15', '(cos(x) - cos^2(2x)) / sin^2(3x)', 'x', '0', '7/18'),
    ('S12_1', 'x / sqrt(1 - cos(x))', 'x', '0', 'Não existe'),
    ('S12_2', 'sqrt(1 - cos(x^2)) / (1 - cos(x))', 'x', '0', 'sqrt(2)'),
    ('S12_3', 'sqrt(cos(x) - 1) / sin^2(x)', 'x', '0', 'não existe em ℝ (fora do domínio)'),
    ('S12_4', 'sqrt(1 - cos(x)) / sqrt(x^2)', 'x', '0', 'sqrt(2)/2'),
    ('S12_5', '(sqrt(3 + x) - sqrt(3)) / sin(2x)', 'x', '0', 'sqrt(3)/12'),
    ('S12_6', 'sin(2020x) / (sqrt(2x + 1) - 1)', 'x', '0', '2020'),
    ('S12_7', '(sqrt(10x + 4) - 2) / sin(20x)', 'x', '0', '1/8'),
    ('S12_8', '(sqrt(1 + sin(2020x)) - sqrt(1 - sin(2020x))) / x', 'x', '0', '2020'),
    ('S12_9', '(sqrt(1 + x^2) - cos(x)) / sin^2(2x)', 'x', '0', '1/4'),
    ('S12_10', '(sqrt(1 + sin^2(x)) - cos(2x)) / x^2', 'x', '0', '5/2'),
    ('S12_11', 'sin^2(3x) / (sqrt(1 + x*sin(2x)) - cos(x))', 'x', '0', '6'),
    ('S12_12', '(sqrt(1 + 2*sin(x)) - sqrt(1 - 3*sin(x))) / tan(2x)', 'x', '0', '5/4'),
    ('S12_13', '(sqrt(2) - sqrt(1 + cos(x))) / tan^2(x)', 'x', '0', 'sqrt(2)/8'),
    ('S12_14', '(2020x - sin(x)) / sqrt(1 - cos(x))', 'x', '0', 'Não existe'),
    ('S12_15', '(1 - sqrt(cos(x))) / sin^2(2x)', 'x', '0', '1/16'),
    ('S12_16', '(1 + x - cos(2020x)) / (1 - sqrt(1 - sin(20x)))', 'x', '0', '1/10'),
    ('S12_17', '(1 - cos(x)*sqrt(cos(2x))) / x^2', 'x', '0', '3/2'),
    ('S12_18', '(cos(x) - sqrt(cos(2x))) / sin^2(x)', 'x', '0', '1/2'),
    ('S12_19', '(sqrt(2) - sqrt(1 + cos(2020x))) / (x*tan(x))', 'x', '0', '510050*sqrt(2)'),
    ('S12_20', '(1 - sqrt(cos(x))) / (1 - cos(sqrt(2x)))', 'x', '0', '0 (somente pela direita)'),
    ('S12_21', '(sqrt(1 + sin^2(x)) - cos(x)) / (sqrt(cos(x)) - sqrt(cos(3x)))', 'x', '0', '1/2'),
    ('S12_22', '(1 - sqrt(cos(x))) / (1 - sqrt(cos(3x)))', 'x', '0', '1/9'),
    ('S12_23', '(1 - sqrt(cos(3x))) / (x*(1 - cos(sqrt(x))))', 'x', '0', '9/2 (somente pela direita)'),
    ('S12_24', '(1 - cos(x)*sqrt(cos(8x))) / (sin^2(x) + 3x^2)', 'x', '0', '33/8'),
    ('S12_25', '(sqrt(x + cos(x)) - sqrt((1 + x)*cos(x))) / sin^2(20x)', 'x', '0', '0'),
    ('S12_26', '(sqrt(1 + cos(x)) - sqrt(1 + cos(2x))) / (sqrt(cos(3x)) - sqrt(cos(4x)))', 'x', '0', '3*sqrt(2)/14'),
    ('S12_27', '(cbrt(x - 1) + cbrt(x + 1))*sin(2x) / (1 - cos(pi*x))', 'x', '0', '8/(3*pi^2)'),
    ('S13_1', '((cos(x))^x - 1) / (1 - cos^3(x))', 'x', '0', '0'),
    ('S13_2', '(1 - 4*cos(x) + 3*cos^2(x)) / (4*cos^2(x) - 5 + cos^3(x))', 'x', '0', '2/11'),
    ('S13_3', '((cos(x))^x - 1) / (1 - cos(x))', 'x', '0', '0'),
    ('S13_4', '((cos(x))^x - 1) / ((cos(x))^x - 1)', 'x', '0', '1'),
    ('S13_5', '(6*sin^2(x) - 7*sin(x) + 1) / (4*sin^2(x) - 4)', 'x', 'pi/2', '5/8'),
    ('S13_6', '(9*sin^3(x) - 7*sin(x) - 2) / (sin^2(x) - 6*sin(x) + 5)', 'x', 'pi/2', '-5'),
    ('S13_7', '(sin^4(x) - 1) / (1 - sin^2(x))', 'x', 'pi/2', '-2'),
    ('S13_8', '((sin(x))^x - 1) / (1 - sin(x))', 'x', 'pi/2', '-pi/2'),
    ('S13_9', '(8*tan^3(x) + 3*tan(x) - 5) / (1 - tan^2(x))', 'x', 'pi/4', 'Não existe'),
    ('S13_10', '(7*tan^3(x) + 2*tan(x) - 9) / (tan^2(x) - 1)', 'x', 'pi/4', '23/2'),
    ('S13_11', '(1 - tan^4(x)) / (tan^3(x) + 1)', 'x', 'pi/4', '0'),
    ('S13_12', '(tan^8(x) - 1) / (1 - 5*tan(x) + 4*tan^3(x))', 'x', 'pi/4', '8/7'),
    ('S13_13', '(3*cot^2(x) + 3*cot(x) - 6) / (cot^2(x) - 1)', 'x', 'pi/4', '9/2'),
    ('S13_14', '(9*cot^3(x) - 2*cot(x) + 7) / (cot^2(x) - 1)', 'x', 'pi/4', 'Não existe'),
    ('S13_15', '(1 - cot^4(x)) / (cot^2(x) + 1)', 'x', 'pi/4', '0'),
    ('S14_1', '(sin(x) - cos(x)) / cos(2x)', 'x', 'pi/4', '-sqrt(2)/2'),
    ('S14_2', '(sin(2x) - cos(2x) - 1) / (cos(x) - sin(x))', 'x', 'pi/4', '-sqrt(2)'),
    ('S14_3', '(cos^3(x) - sin^3(x)) / (1 - tan^2(x))', 'x', 'pi/4', '3*sqrt(2)/8'),
    ('S14_4', '(3 - 4*sin^2(x)) / (2*cos(x) - 1)', 'x', 'pi/3', '2'),
    ('S14_5', '(4*cos^2(x) - 3) / (1 - 2*sin(x))', 'x', '0', '1'),
    ('S14_6', '(2*sin(x) - sin(2x)) / (cos^3(x) - 1)', 'x', '0', '0'),
    ('S14_7', '(tan^2(x) - (1 + sqrt(3))*tan(x) + sqrt(3)) / (sin(x) - sqrt(3)*cos(x))', 'x', '0', '-1'),
    ('S14_8', '(cos^3(x) - sin^3(x)) / cos(2x)', 'x', 'pi/4', '3*sqrt(2)/4'),
    ('S15_1', '(2x - pi) / cos(x)', 'x', 'pi/2', '-2'),
    ('S15_2', 'cos(x) / (pi^2 - 4x^2)', 'x', 'pi/2', '1/(4*pi)'),
    ('S15_3', '(1 - sin(x)) / (pi/2 - x)^2', 'x', 'pi/2', '1/2'),
    ('S15_4', 'tan(2x) / sin(5x - pi/2)', 'x', 'pi/2', '2/5'),
    ('S15_5', '(pi/2 - x) / cos(x)', 'x', 'pi/2', '1'),
    ('S15_6', '(sin(x) + 1) / (2x + pi)^2', 'x', 'pi/2', '1/(2*pi^2)'),
    ('S15_7', '(1 - sqrt(cos(x) + 1)) / (x - pi/2)', 'x', 'pi/2', '1/2'),
    ('S16_1', 'sin(2020x) / sin(2021x)', 'x', 'pi', '-2020/2021'),
    ('S16_2', 'sin(40x) / (x - pi)', 'x', 'pi', '40'),
    ('S16_3', '(1 + cos(x)) / (x - pi)^2', 'x', 'pi', '1/2'),
    ('S16_4', '(1 - sin(x/2)) / (x - pi)^2', 'x', 'pi', '1/8'),
    ('S16_5', '(x^2 - pi^2) / sin(5x)', 'x', 'pi', '-2*pi/5'),
    ('S16_6', '(x - pi) / cos(x/2)', 'x', 'pi', '-2'),
    ('S16_7', '(3 + 3*cos(x)) / (2x - 2*pi)^2', 'x', 'pi', '3/8'),
    ('S16_8', 'sin(4x) / cos(x/2)', 'x', 'pi', '-8'),
    ('S17_1', '(cos(x) - (1/sqrt(3))*sin(x)) / (3x - pi)', 'x', 'pi/3', '-2*sqrt(3)/9'),
    ('S17_2', '(pi - 3x) / (sqrt(3) - 2*sin(x))', 'x', 'pi/3', '3'),
    ('S17_3', '(4x - pi) / (-2*cos(x) + 2*sin(x))', 'x', 'pi/4', 'sqrt(2)'),
    ('S17_4', 'sin(pi/4 - x) / (1 - sqrt(2)*sin(x))', 'x', 'pi/4', '1'),
    ('S17_5', 'sin(pi/6 - x) / (1 - 2*sin(x))', 'x', 'pi/6', 'sqrt(3)/3'),
    ('S17_6', '(cos(x) + sqrt(3)*sin(x)) / (6x + pi)', 'x', '-pi/6', '1/3'),
    ('S17_7', '(2*sin(x) - 2*sqrt(3)*cos(x)) / (5*(pi - 3x))', 'x', 'pi/3', '-4/15'),
    ('S17_8', '(sin(x) - cos(x)) / (x - pi/4)', 'x', 'pi/4', 'sqrt(2)'),
    ('S18_1', 'sin(x - 2) / (x^2 - 3x + 2)', 'x', '2', '1'),
    ('S18_2', 'sin(2*pi*x) / (x^3 - x^2 - x + 1)', 'x', '1', 'Não existe'),
    ('S18_3', '(1 + cos(9*pi*x)) / (x - 1)^2', 'x', '1', '81*pi^2/2'),
    ('S18_4', '(1/2 - sin(pi*x / 6)) / (x - 1)^2', 'x', '1', 'Não existe'),
    ('S18_5', '(1 - x^2 + tan(5*pi*x)) / (x - 1)', 'x', '1', '-2 + 5*pi'),
    ('S18_6', '(1 - sin(pi/4 * x)) / (x - 2)^2', 'x', '4', '1/4'),
    ('S18_7', '(x^2 - 2x + 1) / (1 - sin(pi/2 * x))', 'x', '1', '8/pi^2'),
    ('S18_8', 'cos(pi/2 * x) / (x - 1)', 'x', '1', '-pi/2'),
    ('S19_1', '(e^(6x) - 1) / x', 'x', '0', '6'),
    ('S19_2', '(7*e^(5x) - 7) / (5x)', 'x', '0', '7'),
    ('S19_3', '(e^(x + 3) - e^3) / (-2020x)', 'x', '0', '-exp(3)/2020'),
    ('S19_4', '(7*e^(6x) - 5x - 7) / (4x)', 'x', '0', '37/4'),
    ('S19_5', '(9*e^x + 7*e^(2x) - 16) / (e^x - 1)', 'x', '0', '23'),
    ('S19_6', '(e^(sin^2(x)) - 1) / (2x^2)', 'x', '0', '1/2'),
    ('S19_7', '(e^(e*x) - e^x) / x', 'x', '0', '-1 + e'),
    ('S19_8', '(e^x - e^(6x)) / (sin(8x) - sin(9x))', 'x', '0', '5'),
    ('S19_9', '(8*e^(sin(x)) - 8) / (e^(sin(x)) - 1)', 'x', '0', '8'),
    ('S19_10', '(7*e^(3x) - 3*e^x - 4) / (e^(3x) + 8*e^(2x) - 9)', 'x', '0', '18/19'),
    ('S19_11', '(x^2 + sin(2021x)) / (e^x - 1)', 'x', '0', '2021'),
    ('S19_12', '(e^(sin(x)) - 1) / sin^2(x)', 'x', '0', 'Não existe'),
]


@pytest.mark.parametrize("case_id,expr,var,point,expected", LISTA_335_CASES, ids=[c[0] for c in LISTA_335_CASES])
def test_all_335_limits_from_docx(case_id: str, expr: str, var: str, point: str, expected: str) -> None:
    res = calculate_limit(expr, point, raw_var=var)
    assert res.output == expected, f"[{case_id}] obtido={res.output!r}, esperado={expected!r}"


def test_mpmath_independent_verification_of_expected_table() -> None:
    """
    Verifica de forma independente (via avaliação numérica com mpmath em 100 dígitos,
    sem chamar sympy.limit) que os valores esperados na tabela LISTA_335_CASES batem
    com o comportamento numérico real das funções.
    """
    mp.mp.dps = 100
    param_subs = {
        sp.Symbol("a", real=True): sp.Rational(17, 10),
        sp.Symbol("b", real=True): sp.Rational(23, 10),
        sp.Symbol("m", real=True): sp.Integer(3),
        sp.Symbol("n", real=True): sp.Integer(4),
        sp.Symbol("r", real=True): sp.Integer(5),
    }

    checked = 0
    for case_id, expr, var, point, expected in LISTA_335_CASES:
        if expected.startswith("Depende de") or expected.startswith("Não foi possível"):
            continue
        if "não existe em ℝ" in expected or expected == "Não existe":
            continue

        req = build_request(expr, point, raw_var=var)
        ev = req.eval_expr.subs(param_subs)
        pt_sub = req.point.subs(param_subs) if isinstance(req.point, sp.Basic) else req.point
        f = sp.lambdify(req.var, ev, "mpmath")

        # Extrai valor limpo esperado para o lado analisado
        clean_exp = expected.split(" (supondo")[0].split(" (somente")[0].strip()

        if pt_sub == "+-oo":
            if clean_exp == "±∞":
                assert f(mp.mpf(10) ** 12) > 1e3 and f(-mp.mpf(10) ** 12) < -1e3, case_id
                checked += 1
                continue
            if clean_exp.startswith("±"):
                t_pos = mp.mpmathify(sp.N(sp.sympify(clean_exp[1:].replace("^", "**")), 50))
                assert abs(f(mp.mpf(10) ** 12) - t_pos) < 1e-4, case_id
                assert abs(f(-mp.mpf(10) ** 12) + t_pos) < 1e-4, case_id
                checked += 1
                continue
            if "|" in clean_exp:
                neg_part, pos_part = [p.split(":", 1)[1].strip() for p in clean_exp.split("|")]
                t_neg = mp.mpmathify(sp.N(sp.sympify(neg_part.replace("^", "**")), 50))
                t_pos = mp.mpmathify(sp.N(sp.sympify(pos_part.replace("^", "**")), 50))
                assert abs(f(-mp.mpf(10) ** 12) - t_neg) < 1e-4, case_id
                assert abs(f(mp.mpf(10) ** 12) - t_pos) < 1e-4, case_id
                checked += 1
                continue
            sample_x = mp.mpf(10) ** 12
        elif pt_sub == sp.oo:
            sample_x = mp.mpf(10) ** 12
        elif pt_sub == -sp.oo:
            sample_x = -mp.mpf(10) ** 12
        else:
            p_num = mp.mpmathify(sp.N(pt_sub, 80))
            # Usa offset adaptado para polinômios de grau 2030 ou radicais lentos
            eps = mp.mpf(10) ** (-10)
            sample_x = p_num + eps

        val_num = mp.mpmathify(f(sample_x))
        assert abs(mp.im(val_num)) < 1e-20, f"{case_id}: parte imaginária inesperada {val_num}"

        if clean_exp == "+∞":
            assert mp.re(val_num) > 1e3, case_id
        elif clean_exp == "-∞":
            assert mp.re(val_num) < -1e3, case_id
        else:
            sym_exp = sp.sympify(
                clean_exp.replace("^", "**").replace("ln(", "log("),
                locals={"e": sp.E, "pi": sp.pi, **{k.name: v for k, v in param_subs.items()}},
            )
            target = mp.mpmathify(sp.N(sym_exp, 60))
            # Tolerância compatível com convergência O(sqrt(eps)) em x=10^-10 (~10^-4)
            assert abs(mp.re(val_num) - target) < mp.mpf("5e-3") * (1 + abs(target)), (
                f"{case_id}: mpmath={mp.nstr(val_num, 12)} vs esperado={mp.nstr(target, 12)}"
            )
        checked += 1

    assert checked >= 305


def test_req1_real_domain_one_sided_and_out_of_domain() -> None:
    """Requisito 1: domínio real em sqrt(x) e itens 9.34, 10.8, 12.20, 12.23."""
    assert calculate_limit("sqrt(x)", "0").output == "0 (somente pela direita)"
    assert calculate_limit("sqrt(x)", "0+").output == "0"
    assert calculate_limit("sqrt(x)", "0-").output == "não existe em ℝ (fora do domínio)"
    assert calculate_limit("sin^3(sqrt(x)) / x", "0").output == "0 (somente pela direita)"
    assert calculate_limit("(1 - cos(sqrt(x))) / x", "0").output == "1/2 (somente pela direita)"
    assert calculate_limit("(1 - sqrt(cos(x))) / (1 - cos(sqrt(2x)))", "0").output == "0 (somente pela direita)"
    assert calculate_limit("(1 - sqrt(cos(3x))) / (x*(1 - cos(sqrt(x))))", "0").output == "9/2 (somente pela direita)"


def test_req2_separate_non_existent_depends_and_unknown() -> None:
    """Requisito 2: separa 'Não existe', 'Depende de ...' e 'Não foi possível calcular'."""
    # (a) Realmente não existe (laterais divergentes)
    assert calculate_limit("(x^2 + x + 2) / (x - 2)", "2").output == "Não existe"
    # (b) Depende de parâmetro simbólico
    assert calculate_limit("(x^(n + 1) - n*x - n + 1) / (x - 1)", "1").output == "Depende de n"
    # (c) SymPy lançou exceção ou devolveu Limit sem resolver
    with patch("src.engine.sp.limit", side_effect=NotImplementedError("mock failure")):
        assert calculate_limit("sin(x) / x", "0").output == "Não foi possível calcular"
    x = sp.Symbol("x", real=True)
    with patch("src.engine.sp.limit", return_value=sp.Limit(sp.sin(x) / x, x, 0)):
        assert calculate_limit("sin(x) / x", "0").output == "Não foi possível calcular"


def test_req3_plus_minus_infinity_labels_and_sign_agreement() -> None:
    """Requisito 3: rótulos explícitos -∞/+∞ exceto quando ± acompanha o sinal do infinito."""
    assert calculate_limit("sqrt(x^2 + x + 1) - sqrt(x^2 + 3x - 1)", "+-oo").output == "-∞: 1 | +∞: -1"
    assert calculate_limit("(sqrt(x^2 + 1) - 7x - 2) / sqrt(x^2 - 3x)", "+-oo").output == "-∞: 8 | +∞: -6"
    assert calculate_limit("(x + 1) / sqrt(x^2 - 3x + 2)", "+-oo").output == "±1"
    assert calculate_limit("cbrt(x^4 - 3) / cbrt(8x^3 - 3)", "+-oo").output == "±∞"


def test_req4_symbolic_parameter_assumptions() -> None:
    """Requisito 4: hipóteses explícitas sobre parâmetros genéricos."""
    assert calculate_limit("(x - a)^2 / (x^2 - a^2)", "a").output == "0 (supondo a ≠ 0)"
    assert calculate_limit("((x + 1)^n - (1 + n*x)) / ((x + 1)^n - (1 + m*x))", "0").output == "0 (supondo n ≠ m)"


def test_req5_rationalize_numeric_radicals() -> None:
    """Requisito 5: racionalização de resultado numérico com radicais (Ex. 129)."""
    out = calculate_limit("(x^2 - 3) / (sqrt(x^2 - 1) - sqrt(2))", "2").output
    assert out == "sqrt(2) + sqrt(3)"
