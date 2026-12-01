contract Bittwatt {
     
    function createDate(uint _minsToAdd, uint _secsToAdd) public view returns (uint) {
        uint currentTime = block.timestamp;
        currentTime += _secsToAdd;
        currentTime += _minsToAdd;
        return currentTime;
    }
}