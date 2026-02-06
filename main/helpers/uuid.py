import uuid

def generateFormattedUUID():
    """Generate a new formatted UUID"""
    id = str(uuid.uuid4())
    id = id.replace("-", "").upper()
    return id

def formatUUID(uuid_obj):
    """Format an existing UUID object"""
    if uuid_obj:
        return str(uuid_obj).replace('-', '').upper()
    return None
