# Android App Development — For Dummies (Python Edition)

> Para quem já sabe Python, mexe com banco de dados e regex, mas nunca tocou em Android.

---

## 1. Por que Kotlin e não Python?

Python roda no seu computador (ou num servidor). O Android é um sistema operacional
diferente, que roda em cima da **JVM (Java Virtual Machine)** — uma máquina virtual
que entende apenas bytecode Java/Kotlin.

Pensa assim:

| Conceito | Python world | Android world |
|---|---|---|
| Linguagem principal | Python | Kotlin (ou Java) |
| Runtime | CPython | JVM / ART (Android Runtime) |
| Gerenciador de pacotes | pip | Gradle |
| "requirements.txt" | `requirements.txt` | `gradle/libs.versions.toml` |
| Framework de UI | Tkinter / Flask templates | Jetpack Compose |
| Rodar localmente | `python app.py` | Build → Deploy no emulador ou device |

**Kotlin vs Java** — Kotlin é como se Java tivesse passado por uma reforma. Mais
conciso, null-safe por padrão, muito menos boilerplate. Google adotou Kotlin como
linguagem oficial do Android em 2017. Hoje em dia escolher Java para novo projeto
Android seria como escolher escrever Python 2.

**Kotlin vs Python — primeiras estranhezas:**

```kotlin
// Kotlin — tipagem estática, mas com inferência de tipo
val nome: String = "Rodrigo"   // equivalente a nome: str = "Rodrigo"
var contador = 0                // var = mutável, val = imutável (como const)

// Funções
fun somar(a: Int, b: Int): Int {
    return a + b
}

// Lambda (igual Python, sintaxe diferente)
val dobro = { x: Int -> x * 2 }   // Python: dobro = lambda x: x * 2

// Data class — é tipo um dataclass do Python
data class Usuario(val id: Int, val nome: String)
// Python: @dataclass class Usuario: id: int; nome: str
```

**Null Safety** — a grande virada em relação a Java:

```kotlin
var nome: String = "Rodrigo"   // nunca pode ser null
var apelido: String? = null    // pode ser null (note o ?)

// Acessar campo nullable sem explodir:
val tamanho = apelido?.length  // retorna null se apelido for null
val tamanho2 = apelido ?: 0    // operador Elvis: usa 0 se null
```

---

## 2. O que é Room (e por que não uso SQLite direto)?

Room é a **camada de abstração sobre o SQLite** que o Android oferece oficialmente.
É basicamente o equivalente ao **SQLAlchemy** do mundo Python — você não escreve
SQL na mão na maior parte do tempo; você descreve o modelo e o framework cuida do resto.

### Analogia direta

| Python / SQLAlchemy | Android / Room |
|---|---|
| `Base = declarative_base()` | nada (Room usa anotações) |
| `class User(Base):` | `@Entity data class User` |
| `session.query(User).all()` | `userDao.getAll()` |
| `session.add(user)` | `userDao.insert(user)` |
| `Session / sessionmaker` | `Database.getInstance(context)` |
| Migrations (Alembic) | `Migration(oldVersion, newVersion)` |

### Os três blocos do Room

```
┌─────────────────┐
│    @Entity      │  ← define a tabela (é a sua model class)
└────────┬────────┘
         │
┌────────▼────────┐
│     @Dao        │  ← define as queries (interface com métodos anotados)
└────────┬────────┘
         │
┌────────▼────────┐
│   @Database     │  ← o "engine" — une entities e DAOs
└─────────────────┘
```

**Entity — define a tabela:**

```kotlin
@Entity(tableName = "usuarios")
data class Usuario(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    @ColumnInfo(name = "nome") val nome: String,
    @ColumnInfo(name = "email") val email: String
)
// SQL equivalente: CREATE TABLE usuarios (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, email TEXT)
```

**DAO — define as queries:**

```kotlin
@Dao
interface UsuarioDao {

    @Query("SELECT * FROM usuarios")
    suspend fun getAll(): List<Usuario>          // SELECT * FROM usuarios

    @Query("SELECT * FROM usuarios WHERE id = :id")
    suspend fun getById(id: Int): Usuario?       // WHERE id = ?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insert(usuario: Usuario)         // INSERT OR REPLACE

    @Delete
    suspend fun delete(usuario: Usuario)         // DELETE

    // Room aceita SQL puro também — útil para queries complexas
    @Query("SELECT * FROM usuarios WHERE nome LIKE :pattern")
    suspend fun buscarPorNome(pattern: String): List<Usuario>
    // Chama assim: dao.buscarPorNome("%rod%")  ← mesmo LIKE do SQL
}
```

**Database — o engine:**

```kotlin
@Database(entities = [Usuario::class], version = 1)
abstract class AppDatabase : RoomDatabase() {
    abstract fun usuarioDao(): UsuarioDao

    companion object {
        // Singleton — equivale ao engine do SQLAlchemy
        @Volatile private var INSTANCE: AppDatabase? = null

        fun getInstance(context: Context): AppDatabase {
            return INSTANCE ?: synchronized(this) {
                Room.databaseBuilder(context, AppDatabase::class.java, "app.db")
                    .build()
                    .also { INSTANCE = it }
            }
        }
    }
}
```

### Migrações — como o Alembic, mas manual

Quando você muda o schema (adiciona coluna, renomeia tabela), o Room exige que você
declare a migração ou vai crashar. Sem Alembic automático — você escreve o SQL:

```kotlin
val MIGRATION_1_2 = object : Migration(1, 2) {
    override fun migrate(database: SupportSQLiteDatabase) {
        database.execSQL("ALTER TABLE usuarios ADD COLUMN telefone TEXT DEFAULT ''")
    }
}

// Registra no builder:
Room.databaseBuilder(context, AppDatabase::class.java, "app.db")
    .addMigrations(MIGRATION_1_2)
    .build()
```

---

## 3. Estrutura do projeto Android (Clean Architecture)

```
app/
└── src/main/
    └── java/com/seuapp/
        ├── data/               ← acesso a dados (Room, Retrofit, SharedPrefs)
        │   ├── local/          ← Room: entities, DAOs, Database
        │   └── repository/     ← implementação dos repositórios
        ├── domain/             ← regras de negócio puras (sem Android)
        │   ├── model/          ← modelos de domínio
        │   ├── repository/     ← interfaces (contratos)
        │   └── usecase/        ← lógica de negócio isolada
        └── presentation/       ← UI (Compose, ViewModels)
            ├── viewmodel/
            └── ui/
```

Analogia Python/Flask:

```
data/       → models.py + database.py + crud.py
domain/     → services.py (regras de negócio puras)
presentation/ → routes.py + templates/
```

---

## 4. O que é Jetpack Compose?

É o sistema de UI moderno do Android. Em vez de XML (o jeito antigo), você escreve
a interface em Kotlin usando funções anotadas com `@Composable`.

É reativo — igual ao React. A UI se redesenha automaticamente quando o estado muda.

```kotlin
@Composable
fun TelaLogin(viewModel: LoginViewModel = hiltViewModel()) {
    val uiState by viewModel.uiState.collectAsState()

    Column(modifier = Modifier.padding(16.dp)) {
        TextField(
            value = uiState.email,
            onValueChange = { viewModel.onEmailChange(it) },
            label = { Text("Email") }
        )
        Button(onClick = { viewModel.login() }) {
            Text("Entrar")
        }
    }
}
```

Em Python/Flask você renderizaria um template Jinja. No Compose, a UI é código Kotlin
que "observa" o estado e se atualiza sozinha.

---

## 5. ViewModel — o equivalente ao "controller"

O ViewModel segura o estado da tela e a lógica de apresentação. Ele sobrevive a
rotações de tela (que matam e recriam a Activity).

```kotlin
@HiltViewModel
class LoginViewModel @Inject constructor(
    private val loginUseCase: LoginUseCase
) : ViewModel() {

    private val _uiState = MutableStateFlow(LoginUiState())
    val uiState: StateFlow<LoginUiState> = _uiState.asStateFlow()

    fun login() {
        viewModelScope.launch {           // coroutine — equivale a asyncio
            val result = loginUseCase()
            _uiState.update { it.copy(isLoggedIn = result.isSuccess) }
        }
    }
}
```

---

## 6. Coroutines — o asyncio do Kotlin

Room exige que as chamadas de banco rodem fora da thread principal (a UI trava se
você bloquear). Em Python você usaria `async/await` com asyncio. No Kotlin são as
**Coroutines**.

```kotlin
// Python async
async def buscar_usuario(id: int) -> Usuario:
    return await db.get(id)

// Kotlin coroutine — sintaxe quase idêntica
suspend fun buscarUsuario(id: Int): Usuario {
    return dao.getById(id)
}
```

A palavra `suspend` marca uma função que pode ser pausada (igual `async def`).
`viewModelScope.launch {}` é o equivalente ao `asyncio.create_task()`.

---

## 7. Injeção de Dependência com Hilt

Em Python você passa dependências no construtor ou usa um container (FastAPI faz isso
nativamente). No Android, o Hilt automatiza isso.

```kotlin
// Você declara que quer uma dependência:
@HiltViewModel
class MeuViewModel @Inject constructor(
    private val repo: UsuarioRepository  // Hilt injeta automaticamente
) : ViewModel()

// E registra como criar:
@Module @InstallIn(SingletonComponent::class)
object DatabaseModule {
    @Provides @Singleton
    fun provideDatabase(@ApplicationContext ctx: Context): AppDatabase =
        AppDatabase.getInstance(ctx)

    @Provides
    fun provideUsuarioDao(db: AppDatabase): UsuarioDao = db.usuarioDao()
}
```

---

## 8. Gradle — o pip + Makefile do Android

```toml
# gradle/libs.versions.toml — equivale ao requirements.txt
[versions]
room = "2.6.1"
hilt = "2.51.1"

[libraries]
room-runtime = { group = "androidx.room", name = "room-runtime", version.ref = "room" }
hilt-android = { group = "com.google.dagger", name = "hilt-android", version.ref = "hilt" }
```

```kotlin
// build.gradle.kts — declara as dependências
dependencies {
    implementation(libs.room.runtime)
    implementation(libs.hilt.android)
    ksp(libs.room.compiler)   // ksp = gerador de código em compile time
}
```

`ksp` (Kotlin Symbol Processing) é importante para Room e Hilt — eles geram código
automaticamente em tempo de compilação a partir das anotações (`@Entity`, `@Dao` etc.).
É como um decorador Python que roda antes de você executar o programa.

---

## 9. Fluxo completo de uma feature (exemplo: listar usuários)

```
Tela (Compose)
    │  observa StateFlow
    ▼
ViewModel
    │  chama UseCase
    ▼
UseCase (domain)
    │  chama Repository interface
    ▼
Repository (data)
    │  chama DAO
    ▼
DAO (Room)
    │  executa SQL no SQLite
    ▼
SQLite (arquivo .db no device)
```

Equivalente Flask:

```
Template Jinja
    │
Route handler
    │
Service
    │
Repository / CRUD
    │
SQLAlchemy ORM
    │
SQLite / PostgreSQL
```

---

## 10. Resumo rápido — Dicionário Python → Android

| Python | Android / Kotlin |
|---|---|
| `str`, `int`, `bool` | `String`, `Int`, `Boolean` |
| `list[x]` | `List<X>` |
| `dict[str, int]` | `Map<String, Int>` |
| `None` | `null` |
| `Optional[str]` | `String?` |
| `async def` | `suspend fun` |
| `asyncio.create_task` | `scope.launch {}` |
| `@dataclass` | `data class` |
| `SQLAlchemy model` | `@Entity data class` |
| `session.query()` | `@Query` no DAO |
| `Alembic migration` | `Migration(v1, v2)` |
| `requirements.txt` | `libs.versions.toml` |
| `pip install` | dependência no `build.gradle.kts` |
| `pytest` | JUnit + Espresso |
| `logging.info()` | `Log.i("TAG", "mensagem")` |
| `if __name__ == "__main__"` | `MainActivity.onCreate()` |
