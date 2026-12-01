contract TimedCrowdsale {
    uint public startTime = 0;

     
    function TimedCrowdsal(uint256 _startTime) public returns (bool) {
        require(_startTime >= block.timestamp, "Start time must be in the future");
        startTime = _startTime;
        return true;
    }
}