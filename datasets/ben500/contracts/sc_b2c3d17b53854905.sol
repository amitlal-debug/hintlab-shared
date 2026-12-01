contract KingOfTheHill {
    uint public unlockTime;

     
    function claimThrone() public {
        require(block.timestamp >= unlockTime, "Too early to claim");
        msg.sender.transfer(address(this).balance);
    }
}