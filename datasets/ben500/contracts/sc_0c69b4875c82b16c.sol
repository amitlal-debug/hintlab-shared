contract LockYourLove {
    struct LoveRecord {
        address loverAddress;
        uint blockNumber;
        uint timestamp;
        string message;
        string url;
    }

    address public owner;
    mapping (bytes32 => LoveRecord) private loveRecords;
    uint public price;

    function addLovers(bytes32 loveHash, string memory loveMessage, string memory loveUrl) payable {
        require(msg.value >= price);
        loveRecords[loveHash] = LoveRecord(msg.sender, block.number, block.timestamp, loveMessage, loveUrl);
        owner.transfer(price);
    }
}