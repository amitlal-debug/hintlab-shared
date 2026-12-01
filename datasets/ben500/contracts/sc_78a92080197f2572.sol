contract SmartVows {
    Event[] public lifeEvents;

    struct Event {
        uint timestamp;
        string eventName;
        string eventDescription;
        string message;
    }

     
    function saveLifeEvent(string _name, string _description, string _msg) private {
        lifeEvents.push(Event(block.timestamp, _name, _description, _msg));
        return;
    }
}