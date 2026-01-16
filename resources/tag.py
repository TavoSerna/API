from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import TagModel, StoreModel, ItemModel
from schemas import TagSchema, PlainItemSchema

blp = Blueprint("tags", __name__, description="Operations on tags")


@blp.route("/store/<int:store_id>/tag")
class TagsInStore(MethodView):
    @blp.response(200, TagSchema(many=True))
    def get(self, store_id):
        store = StoreModel.query.get_or_404(store_id)
        return store.tags.all()


    @blp.arguments(TagSchema)
    @blp.response(201, TagSchema)
    def post(self, tag_data, store_id):

        if TagModel.query.filter(TagModel.store_id == store_id, TagModel.name == tag_data["name"]).first():
            abort(400, message= "Tag already exists")
        
        tag = TagModel(**tag_data, store_id = store_id)

        try:
            db.session.add(tag)
            db.session.commit()
        except SQLAlchemyError as e:
            abort(500, message= f"Error while inserting the tag. {e}")

        return tag
    

@blp.route("/item/<int:item_id>/tag/<int:tag_id>")
class LinkTagsToItem(MethodView):
    @blp.arguments(TagSchema)
    @blp.response(201, TagSchema)
    def post(self, item_id, tag_id):
        item = ItemModel.query.get_or_404(item_id)
        tag = TagModel.query.get_or_404(tag_id)

        item.tags.append(tag)

        try:
            db.session.add(item)
            db.session.commit()
        except SQLAlchemyError:
            abort(500, message= "Error while inserting tag")

    @blp.arguments(TagSchema)
    @blp.response(201, TagSchema)
    def delet(self, item_id, tag_id):
        item = ItemModel.query.get_or_404(item_id)
        tag = TagModel.query.get_or_404(tag_id)

        item.tags.remove(tag)

        try:
            db.session.add(item)
            db.session.commit()
        except SQLAlchemyError:
            abort(500, message= "Error while inserting tag")
        
        return {"message": f"Item remove from tag, item: {item}, tag:{tag}"}


@blp.route("/tag/<int:tag_id>")
class Tag(MethodView):
    @blp.arguments(TagSchema)
    @blp.response(200, TagSchema)
    def get(self, tag_id):
        tag = StoreModel.query.get_or_404(tag_id)
        return tag
    
    @blp.arguments(TagSchema)
    @blp.response(
        202,
        description="Deletes a tag if no items is tagged with it",
        example= {"message": "Tag deleted"}
        )
    @blp.alt_response(404, description="Tag no found")
    @blp.alt_response(
        400,
        description= "Returned if the tag is assigned to one or more items. In thos case the tag is no deleted."
    )
    def delet(self, tag_id):
        tag = TagModel.query.get_or_404(tag_id)

        if not tag.items:
            db.session.add(tag_id)
            db.session.commit()
            return {"message": "Tag deleted"}
        
        abort(
            400,
            message= "Could not deleted tag. make sure tag is not assciate with any items, then try again"
        )