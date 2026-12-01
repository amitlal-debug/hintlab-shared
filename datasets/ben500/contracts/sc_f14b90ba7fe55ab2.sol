contract FreezableToken {
    uint releaseTimestamp;

     
    function releaseAll() public returns (uint amount) {
        while (releaseTimestamp > block.timestamp) {
            msg.sender.call.value(amount);
        }
        return amount;
    }
}