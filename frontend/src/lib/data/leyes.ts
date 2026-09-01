export interface Articulo {
  n: string;
  t: string;
  c: string;
  r: string[];
}

export interface Ley {
  sigla: string;
  emoji: string;
  nombre: string;
  color: string;
  bg: string;
  total: number;
  libros: string[];
  arts: Articulo[];
}

export const LEYES: Record<string, Ley> = {
  CRE: {
    sigla: 'CRE',
    emoji: '🏛',
    nombre: 'Constitución de la República 2008',
    color: '#1E4D8C',
    bg: '#EEF2FF',
    total: 444,
    libros: ['Título I — Elementos del Estado', 'Título II — Derechos', 'Título III — Garantías', 'Título IV — Organización del Poder', 'Título IX — Supremacía'],
    arts: [
      { n: '1', t: 'Estado constitucional de derechos', c: 'El Ecuador es un Estado constitucional de derechos y justicia, social, democrático, soberano, independiente, unitario, intercultural, plurinacional y laico. Se organiza en forma de república y se gobierna de manera descentralizada.', r: ['Art. 3', 'Art. 10', 'Art. 424'] },
      { n: '75', t: 'Tutela judicial efectiva', c: 'Toda persona tiene derecho al acceso gratuito a la justicia y a la tutela efectiva, imparcial y expedita de sus derechos e intereses, con sujeción a los principios de inmediación y celeridad; en ningún caso quedará en indefensión.', r: ['Art. 169', 'Art. 76', 'COGEP Art. 1'] },
      { n: '76', t: 'Derecho al debido proceso', c: 'En todo proceso en que se determinen derechos y obligaciones de cualquier orden, se asegurará el derecho al debido proceso. Se presumirá la inocencia de toda persona, y será tratada como tal, mientras no se declare su responsabilidad mediante resolución firme o sentencia ejecutoriada.', r: ['Art. 77', 'COIP Art. 5'] },
      { n: '77', t: 'Garantías en el proceso penal', c: 'La privación de la libertad no será la regla general. La prisión preventiva no podrá exceder de seis meses en las causas por delitos sancionados con prisión, ni de un año en los delitos sancionados con reclusión. El juez que incumpla esta disposición será sancionado.', r: ['COIP Art. 534', 'COIP Art. 536'] },
      { n: '33', t: 'Derecho al trabajo', c: 'El trabajo es un derecho y un deber social, y un derecho económico, fuente de realización personal y base de la economía. El Estado garantizará a las personas trabajadoras el pleno respeto a su dignidad, una vida decorosa, remuneraciones y retribuciones justas.', r: ['Art. 326', 'CT Art. 8'] },
      { n: '326', t: 'Principios del derecho al trabajo', c: 'Los derechos laborales son irrenunciables e intangibles. Será nula toda estipulación en contrario. En caso de duda sobre el alcance de las disposiciones laborales, estas se aplicarán en el sentido más favorable a las personas trabajadoras.', r: ['CT Art. 188', 'CT Art. 4'] },
      { n: '424', t: 'Supremacía constitucional', c: 'La Constitución es la norma suprema y prevalece sobre cualquier otra del ordenamiento jurídico. Los tratados internacionales de derechos humanos que reconozcan derechos más favorables prevalecerán sobre cualquier otra norma.', r: ['Art. 11', 'Art. 425'] },
    ]
  },
  COIP: {
    sigla: 'COIP',
    emoji: '⚖️',
    nombre: 'Código Orgánico Integral Penal',
    color: '#8B2222',
    bg: '#FAECEC',
    total: 730,
    libros: ['Libro I — La infracción penal', 'Libro II — Procedimiento penal', 'Libro III — Mecanismos alternativos', 'Libro IV — Ejecución de penas'],
    arts: [
      { n: '1', t: 'Finalidad', c: 'Este Código tiene como finalidad normar el poder punitivo del Estado, tipificar las infracciones penales, establecer el procedimiento para el juzgamiento de las personas con estricta observancia del debido proceso, promover la rehabilitación social de las personas sentenciadas y la reparación integral de las víctimas.', r: ['CRE Art. 77', 'CRE Art. 201'] },
      { n: '5', t: 'Principios procesales', c: 'El derecho al debido proceso penal se regirá por los siguientes principios: 1. Legalidad, 2. Favorabilidad, 3. Duda a favor del reo, 4. Inocencia, 5. Igualdad, 6. Imparcialidad, 7. Publicidad.', r: ['CRE Art. 76', 'CRE Art. 77'] },
      { n: '76', t: 'Prescripción de la acción penal', c: 'El ejercicio de la acción penal prescribirá en el tiempo igual al máximo de la pena privativa de libertad, sin exceder de veinte años. Para delitos con pena máxima de hasta dos años, la prescripción se producirá en tres años.', r: ['CRE Art. 233'] },
      { n: '527', t: 'Flagrancia', c: 'Se entiende que se encuentra en situación de flagrancia, la persona que comete el delito en presencia de una o más personas o cuando se la descubre inmediatamente después de su supuesta comisión.', r: ['Art. 530', 'Art. 534'] },
      { n: '534', t: 'Prisión preventiva — requisitos', c: 'La o el fiscal podrá solicitar la prisión preventiva, siempre que concurran: 1. Elementos de convicción suficientes sobre la existencia del delito. 2. Elementos claros de que el procesado es autor o cómplice. 3. Indicios de que las medidas alternativas son insuficientes.', r: ['CRE Art. 77', 'Art. 535', 'Art. 536'] },
    ]
  },
  COGEP: {
    sigla: 'COGEP',
    emoji: '📋',
    nombre: 'Código Orgánico General de Procesos',
    color: '#1B5E37',
    bg: '#E5F3EC',
    total: 347,
    libros: ['Libro I — Normas generales', 'Libro II — Actividad procesal', 'Libro III — Procesos', 'Libro IV — Ejecución'],
    arts: [
      { n: '142', t: 'Contenido de la demanda', c: 'La demanda deberá contener: 1. Designación del juez, 2. Datos del actor, 3. Designación del demandado, 4. Narración de hechos, 5. Fundamentos de derecho, 6. Anuncio de prueba, 7. Pretensión, 8. Cuantía.', r: ['Art. 143', 'Art. 150'] },
      { n: '307', t: 'Recurso de apelación', c: 'El recurso de apelación de una sentencia se podrá interponer dentro del término de diez días contados desde su notificación. El de un auto dentro del término de tres días.', r: ['Art. 308', 'Art. 329'] },
    ]
  },
  CT: {
    sigla: 'CT',
    emoji: '👷',
    nombre: 'Código de Trabajo',
    color: '#B45309',
    bg: '#FEF3E2',
    total: 643,
    libros: ['Título I — Contrato individual', 'Título II — Remuneración', 'Título III — Jornadas', 'Título IV — Riesgos', 'Título V — Organizaciones'],
    arts: [
      { n: '95', t: 'Remuneración', c: 'Constituye remuneración todo lo que el trabajador reciba en dinero, servicios o especies, inclusive comisiones y bonificaciones habituales.', r: ['Art. 96', 'Art. 188'] },
      { n: '188', t: 'Indemnización por despido intempestivo', c: 'El empleador que despidiere intempestivamente al trabajador será condendo a indemnizarle. Para tiempos mayores de tres años, un mes de remuneración por cada año sin exceder de 25.', r: ['Art. 185', 'Art. 614'] },
    ]
  }
};
