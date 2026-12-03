#practica 1
from fastapi import FastAPI, Body, Path, Query, Response,Depends,Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.security import HTTPBearer
from fastapi.middleware.cors import CORSMiddleware
from user_jwt import createToken, validateToken

from database import Session, Base, engine
from models.movie import Movie as ModelMovie
from fastapi.encoders import jsonable_encoder

# Practica 4 

from pydantic import BaseModel, Field
from typing import Optional

########################

class BearerJWT(HTTPBearer):
    async def __call__(self,request:Request):
        auth = await super().__call__(request)
        data = validateToken(auth.credentials)
        if data['email'] != 'prueba@gmail.com':
            raise HTTPException(status_code=403,detail='Credenciales incorrectas')

class Movie(BaseModel):
    id: Optional[int] = None
    title: str = Field(default="Titulo de la pelicula",min_length=3,max_length=60)
    overview: str = Field(default="Descripcion de la pelicula",min_length=15,max_length=60)
    year: int = Field(default=2020)
    rating: float = Field(ge=1,le=10)
    category: str = Field(min_length=3,max_length=15, default="Categoria de la pelicula")


class MovieUpdate(BaseModel):
    title: str = Field(default="Titulo de la pelicula",min_length=3,max_length=60)
    overview: str = Field(default="Descripcion de la pelicula",min_length=15,max_length=60)
    year: int = Field(default=2020)
    rating: float = Field(ge=1,le=10)
    category: str = Field(min_length=3,max_length=15, default="Categoria de la pelicula")

class MovieUpdateDB(BaseModel):
    title: Optional[str] = Field(default="Titulo de la pelicula",min_length=3,max_length=60)
    overview: Optional[str] = Field(default="Descripcion de la pelicula",min_length=15,max_length=60)
    year: Optional[int] = Field(default=2020)
    rating: Optional[float] = Field(ge=1,le=10,default=1)
    category: Optional[str] = Field(min_length=3,max_length=15, default="Categoria de la pelicula")


app = FastAPI(
    title="My FastAPI Application",
    description="This is a sample FastAPI application.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


@app.get("/",tags=["Inicio"])
def read_root():
    return HTMLResponse('<h2>Hola mundo!</h2>')


#practica 2 

movies = [
    {"id": 1,
     "title":"El padrino",
     "overview": "El padrino es una película de crimen y drama estadounidense de 1972 dirigida por Francis Ford Coppola, basada en la novela homónima de Mario Puzo.",
     "year": "1972",
     "rating": 9.2,
     "category": "Crime"
     },
    {"id": 2,
     "title":"El caballero oscuro",
     "overview": "El caballero oscuro es una película de superhéroes estadounidense de 2008 dirigida por Christopher Nolan, basada en el personaje de DC Comics Batman.",
     "year": "2008",
     "rating": 9.0,
     "category": "Action"
    }, 
    {"id": 3,
     "title":"Pulp Fiction",
     "overview": "Pulp Fiction es una película de crimen y drama estadounidense de 1994 dirigida por Quentin Tarantino, que entrelaza varias historias de criminales en Los Ángeles.",
     "year": "1994",
     "rating": 8.9,
     "category": "Crime"
    },
    {"id": 4,
     "title":"Forrest Gump",
     "overview": "Forrest Gump es una película de comedia dramática estadounidense de 1994 dirigida por Robert Zemeckis, basada en la novela homónima de Winston Groom.",
     "year": "1994",
     "rating": 8.8,
     "category": "Drama"}
]

@app.get("/movies", tags=["Movies"])
def get_movies():
    return movies

@app.get("/movies/{id}", tags=["Movies"])
def get_movie_by_id(id: int):
    for movie in movies:
        if movie["id"] == id:
            return movie
    return {"message": "Película no encontrada"}

@app.get("/movies/", tags=["Movies"])
def get_movies_by_category(category:str,rating:float=0):
    return [ movie for movie in movies if movie["category"] == category or movie["rating"] == rating ]

#practica 3 
@app.post('/movies',tags=['Movies'])
def create_movie(
    id:int = Body(),
    title:str = Body(),
    overview:str = Body(),
    year:int = Body(),
    rating:float = Body(),
    category:str = Body(),
):  
    movies.append({
        "id":id,
        "title":title,
        "overview":overview,
        "year":year,
        "rating":rating,
        "category":category,
    })


@app.put("/movies/{id}",tags=['Movies'])
def update_movie(
    id:int,
    title:str = Body(),
    overview:str = Body(),
    year:int = Body(),
    rating:float = Body(),
    category:str = Body(),
): 
    for movie in movies:
         if movie["id"] == id:
            movie['title'] = title
            movie['overview'] = overview
            movie['year'] = year
            movie['rating'] = rating
            movie['category'] = category
            return movie
    return {"message":"Pelicula no encontrada"}

@app.delete('/movies/{id}',tags=['Movies'])
def delete_movie(
    id:int
):
    index = id - 1
    if movies.pop(index):
        return movies



#practica 4

@app.get("/movie", tags=["Movies - Practica 4"])
def get_movies():
    return movies

@app.get("/movie/{id}", tags=["Movies - Practica 4"])
def get_movie_by_id(id: int = Path(ge=1, le=100)):
    for movie in movies:
        if movie["id"] == id:
            return movie
    return {"message": "Película no encontrada"}

@app.get("/movie/", tags=["Movies - Practica 4"])
def get_movies_by_category(category:str = Query(min_length=3, max_length=15)):
    return [ movie for movie in movies if movie["category"] == category]


@app.post('/movie',tags=['Movies - Practica 4'])
def create(
    movie: Movie
):  
    movies.append(
        movie.dict()
    )
    return movie.dict()


@app.put("/movie/{id}",tags=['Movies - Practica 4'])
def update_movie(
  id:int ,item: MovieUpdate
): 
    for movie in movies:
         if movie["id"] == id:
            movie['title'] = item.title
            movie['overview'] = item.overview
            movie['year'] = item.year
            movie['rating'] = item.rating
            movie['category'] = item.category
            return movie
    return {"message":"Pelicula no encontrada"}

@app.delete('/movie/{id}',tags=['Movies - Practica 4'])
def delete_movie(
    id:int
):
    index = id - 1
    if movies.pop(index):
      return None
    return {"message":"No se encontro pelicula"}


#===============
#practica 5
#===============

@app.get("/portal")
async def get_portal(teleport:bool) -> Response:
    if teleport:
        return RedirectResponse(url='https://www.cloudflare.com/')
    return JSONResponse({"message":"Redireccionando a portal"},200)


@app.get("/movie2", tags=["Movies - Practica 5"],status_code=200,dependencies=[Depends(BearerJWT())]) 
def get_movies() -> Response :
    return JSONResponse({"movies" : movies},200)

@app.get("/movie2/{id}", tags=["Movies - Practica 5"],status_code=200,dependencies=[Depends(BearerJWT())])
def get_movie_by_id(id: int = Path(ge=1, le=100)) -> Response :
    for movie in movies:
        if movie["id"] == id:
            return JSONResponse({"movie":movie},200)
    return {"message": "Película no encontrada"}


@app.post('/movie2',tags=['Movies - Practica 5'],dependencies=[Depends(BearerJWT())])
def create(
    movie: Movie
) -> Response:  
    movies.append(
        movie.dict()
    )

    return JSONResponse({"message":"Pelicula agregada","movie":movie.dict()},200) 

@app.put("/movie2/{id}",tags=['Movies - Practica 5'],status_code=200,dependencies=[Depends(BearerJWT())])
def update_movie(
  id:int ,item: MovieUpdate
) -> Response: 
    for movie in movies:
         if movie["id"] == id:
            movie['title'] = item.title
            movie['overview'] = item.overview
            movie['year'] = item.year
            movie['rating'] = item.rating
            movie['category'] = item.category
            return JSONResponse({"message":"Pelicula actualizada","movie": movie},200)
    return {"message":"Pelicula no encontrada"}


@app.delete('/movie2/{id}',tags=['Movies - Practica 5'], status_code=200,dependencies=[Depends(BearerJWT())])
def delete_movie(
    id:int
) -> Response:
    index = id - 1
    if movies.pop(index):
        return JSONResponse({"message":"Pelicula eliminada"},200)
    return JSONResponse({"message":"Pelicula no encontrada"},404)
    


#===============================================================================
#+================================================================================
#===============================================================================
#+================================================================================



class User(BaseModel):
    email:str = Field(default='prueba@gmail.com')
    password:str = Field(default='p@ssword1234!')

@app.post('/login',tags=['authentication'])
def login(user:User):
    print(user)
    if user.email == 'prueba@gmail.com' and user.password == 'p@ssword1234!':
        token:str = createToken(user.dict())
        print(token)
        return JSONResponse({"token":token,"user":user.dict()},200)



#==========================================
#=========================================

@app.post('/movieDB',tags=['Movies - Database'],dependencies=[Depends(BearerJWT())])
def create(
    movie: MovieUpdate
) -> Response:  
    db = Session()
    newMovie = ModelMovie(**movie.dict())
    db.add(newMovie)
    db.commit()
    return JSONResponse({"message":"Pelicula anadida","movie":movie.dict()},201)


@app.get("/movieDB", tags=["Movies - Database"],status_code=200,dependencies=[Depends(BearerJWT())]) 
def get_movies() -> Response :
    db = Session()
    data = db.query(ModelMovie).all()
    return JSONResponse(jsonable_encoder(data),200)


@app.get("/movieDB/{id}", tags=["Movies - Database"],status_code=200,dependencies=[Depends(BearerJWT())])
def get_movie_by_id(id: int = Path(ge=1, le=100)) -> Response :
    db = Session()
    data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
    if not data:
        return JSONResponse({"message":"Pelicula no encontrada"},404)
    return JSONResponse(jsonable_encoder(data),200)


@app.patch('/moviesDB/{id}', tags=['Movies - Database'],status_code=200,dependencies=[Depends(BearerJWT())])
def movie_update(data:MovieUpdateDB, id:int) -> Response:

    db = Session()

    movie = db.query(ModelMovie).filter(ModelMovie.id == id).first()

    if not movie:
        raise HTTPException(status_code=404,detail='Pelicula no encontrada')

    update_data = data.model_dump(exclude_unset=True)

    for field,value in update_data.items():
        setattr(movie,field,value)

    db.commit()
    db.refresh(movie)

    return JSONResponse({'message':"Pelicula actualizada","pelicula":jsonable_encoder(movie)},200)


@app.delete('/movieDB/{id}', tags=['Movies - Database'], status_code=204,dependencies=[Depends(BearerJWT())])
def delete_movie(id: int) -> Response:
    
    db = Session()

    movie = db.query(ModelMovie).filter(ModelMovie.id == id).first()

    if not movie:
        raise HTTPException(status_code=404,detail='Pelicula no encontrada')
    
    db.delete(movie)
    db.commit()








    