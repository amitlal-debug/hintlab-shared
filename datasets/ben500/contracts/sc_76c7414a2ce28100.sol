contract MuskTokenVault {
     
    uint256 public totalVestingPhases = 8;

     
    uint256 public lockStartTime = 0;

     
    function getCurrentVestingPhase() public view returns(uint256) {
        uint256 elapsedTime = block.timestamp - lockStartTime;

         
        if(elapsedTime > totalVestingPhases) {
            elapsedTime = totalVestingPhases;
        }
        return elapsedTime;
    }
}