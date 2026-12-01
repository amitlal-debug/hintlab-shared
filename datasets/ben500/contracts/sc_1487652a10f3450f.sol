contract ArenaPool {

     
    function sendArena() external returns (uint64){
        uint64 nextEventTime;
        uint64 currentTimestamp = uint64(block.timestamp);
        nextEventTime = currentTimestamp + 21600;  
        return nextEventTime;
    }
}