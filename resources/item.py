
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import jwt_required, get_jwt
from sqlalchemy.exc import SQLAlchemyError


from db import db
from models import ItemModel
from schemas import ItemSchema, ItemUpdateSchema

blp = Blueprint("items", __name__, description="Operations on items")

@blp.route("/item")
class ItemList(MethodView):

    @jwt_required()
    @blp.response(200, ItemSchema(many=True))
    def get(self):
        #return {"items": list(items.values())}
        #return items.values()
        return ItemModel.query.all()
    
    @jwt_required(fresh=True)
    @blp.arguments(ItemSchema)
    @blp.response(201, ItemSchema)
    def post(self, item_data):
        #item_data = request.get_json()

        #if ("price" not in item_data or "name" not in item_data or "item_id" not in item_data):
        #    abort(400, message="Bad request, is missing price or name or item_id")

        #for item in items.values():
        #    if item['name']==item_data['name'] and item['store_id']==item_data['store_id']:
        #        abort(400,message="Item already exists")
        
        #item_id = uuid.uuid4().hex
        #item = {**item_data, "id": item_id}
        #items[item_id] = item

        item = ItemModel(**item_data)

        try:
            db.session.add(item)
            db.session.commit()
        except SQLAlchemyError:
            abort(500, message= "Error while inserting the item")



        #return item, 201
        return item

@blp.route("/item/<int:item_id>")
class Item(MethodView):
    @jwt_required()
    @blp.response(200, ItemSchema)
    def get(self, item_id):
        #try:
        #    return items[item_id]
        #except KeyError:          
        #    abort (404, message = "Item not found")
        item = ItemModel.query.get_or_404(item_id)
        return item

    @jwt_required()
    def delete(self, item_id):
        #try:
        #    del items[item_id]
        #    return {"message":"Item delete"}
        #except KeyError:           
        #    abort (404, message = "Item not found")
        jwt = get_jwt()
        if not jwt.get("is-admin"):
            abort (401, message = "Admin privilege required")

        item = ItemModel.query.get_or_404(item_id)
        db.session.delete(item)
        db.session.commit()
        return {"message": "Item deleted"}
        
    @jwt_required()
    @blp.arguments(ItemUpdateSchema)
    @blp.response(200, ItemUpdateSchema)
    def put(self, item_data, item_id):
        #item_data = request.get_json()

        #if ("price" not in item_data or "name" not in item_data):
        #    abort(400, message="Bad request, is missing price or name or item_id")
        '''
        try:
            item=items[item_id]. 
            item |= item_data

        except KeyError:           
            abort (404, message = "Item not found")
        '''
        item = ItemModel.query.get(item_id)
        if item:
            item.price = item_data["price"]
            item.name = item_data["name"]
        else:
            item = ItemModel(id= item_id, **item_data)
        
        db.session.add(item)
        db.session.commit()

        